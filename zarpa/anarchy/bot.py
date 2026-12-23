"""El cliente de la API de bots de Anarchy (https://api.anarchyapps.org/bot-api/v1).

Una ruta, una función; los eventos llegan por consulta (``events``/``run``, sin servidor ni URL
pública) o por webhook (``zarpa.anarchy.verify_webhook``). Asíncrono, sobre httpx.
"""
from __future__ import annotations

import asyncio
import json
import random
import time
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Any, TypeVar
from urllib.parse import quote

import httpx

from zarpa.anarchy.errors import AnarchyError
from zarpa.anarchy.objects import Button, Embed, Event, LiveGrant, LiveRoom, Me, Message, Thread
from zarpa.utils import log

API = "https://api.anarchyapps.org/bot-api/v1"

Handler = Callable[[Event], Awaitable[Any]]
H = TypeVar("H", bound=Handler)

#lo que acepta update_profile y su nombre en la API
PROFILE_FIELDS = {
	"name": "name", "status": "status", "command_prefix": "commandPrefix", "bio": "bio",
	"background_color": "backgroundColor", "accent_color": "accentColor", "cover_animation": "coverAnimation",
	"cover": "cover", "gallery": "gallery",
}


def image_type(data: bytes) -> str:
	"""
	The content type of a PNG, JPEG, WebP or GIF image, by its first bytes.

	:param data: The image bytes.
	:raises ValueError: If it is not one of those formats.
	"""
	if data.startswith(b"\x89PNG\r\n\x1a\n"):
		return "image/png"
	if data.startswith(b"\xff\xd8\xff"):
		return "image/jpeg"
	if data[:6] in (b"GIF87a", b"GIF89a"):
		return "image/gif"
	if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
		return "image/webp"
	raise ValueError("Anarchy accepts PNG, JPEG, WebP or GIF images")


def _segmento(valor: str | int) -> str:
	return quote(str(valor), safe="")


def _boton(boton: Button | Mapping[str, str]) -> dict[str, str]:
	if isinstance(boton, Button):
		return boton.to_dict()
	return {"id": str(boton["id"]), "label": str(boton["label"])}


def _segundos(valor: str | None) -> float | None:
	try:
		return float(valor) if valor else None
	except ValueError:
		return None


@dataclass(frozen=True)
class _Comando:
	handler: Handler
	staff_only: bool


class AnarchyBot:
	"""
	A bot of Anarchy: a developer bot (Settings › Developers) or the community bot (ACM › Community bot).

	:param token: The bot token (``anb_...``). Keep it in an environment variable.
	:param base_url: The API base.
	:param timeout: Seconds per request (more than the 25 s of the long poll).
	:param max_retries: Retries after a network error, a 429 or a 503 (waiting ``Retry-After``).
	:param cursor_file: A file where :meth:`events` keeps its cursor: after a restart nothing is lost or repeated.
	:param transport: An httpx transport (for tests or proxies).

	Example::

		bot = AnarchyBot(os.environ["BOT_TOKEN"])

		@bot.command("ping")
		async def ping(event):
			await bot.send(event.thread_id, "pong", reply_to=event.message_id)

		asyncio.run(bot.run())
	"""

	def __init__(
		self,
		token: str,
		*,
		base_url: str = API,
		timeout: float = 40.0,
		max_retries: int = 3,
		cursor_file: str | Path | None = None,
		transport: httpx.AsyncBaseTransport | None = None,
	) -> None:
		if not token:
			raise ValueError("The bot token is empty")
		self.base_url = base_url.rstrip("/")
		self.max_retries = max_retries
		self.cursor_file = Path(cursor_file) if cursor_file else None
		#el cursor de la cola de eventos: lo mueve events()
		self.cursor: str | None = None
		#lo que devolvió GET /me al arrancar run()
		self.info: Me | None = None
		self._http = httpx.AsyncClient(
			base_url=self.base_url, timeout=timeout, transport=transport,
			headers={"Authorization": f"Bot {token}", "User-Agent": "zarpa (anarchy)"},
		)
		self._handlers: dict[str, list[Handler]] = {}
		self._commands: dict[str, _Comando] = {}
		self._running = False

	#se cambia en las pruebas para no esperar de verdad
	_sleep: Callable[[float], Awaitable[None]] = staticmethod(asyncio.sleep)

	async def __aenter__(self) -> AnarchyBot:
		return self

	async def __aexit__(self, tipo: type[BaseException] | None, error: BaseException | None, traza: TracebackType | None) -> None:
		await self.close()

	async def close(self) -> None:
		"""Closes the HTTP connections."""
		await self._http.aclose()

	#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
	#las peticiones

	async def _request(
		self,
		method: str,
		path: str,
		*,
		body: Any = None,
		content: bytes | None = None,
		params: Mapping[str, str] | None = None,
		idempotency_key: str | None = None,
	) -> dict[str, Any]:
		cabeceras: dict[str, str] = {}
		if content is not None:
			cabeceras["Content-Type"] = image_type(content)
		if idempotency_key:
			cabeceras["Idempotency-Key"] = idempotency_key
		intento = 0
		while True:
			try:
				respuesta = await self._http.request(method, path, json=body, content=content, params=params, headers=cabeceras)
			except httpx.TransportError as exc:
				if intento >= self.max_retries:
					raise AnarchyError(0, "network", str(exc) or type(exc).__name__) from exc
				intento += 1
				await self._sleep(intento)
				continue
			try:
				datos = json.loads(respuesta.content) if respuesta.content else {}
			except (json.JSONDecodeError, UnicodeDecodeError):
				datos = {"anarchy:message": respuesta.text[:200]}
			if not isinstance(datos, dict):
				datos = {}
			if respuesta.status_code < 400:
				return datos
			error = AnarchyError(
				respuesta.status_code,
				str(datos.get("anarchy:error") or "unknown"),
				str(datos.get("anarchy:message") or respuesta.reason_phrase),
				code=datos.get("anarchy:statuscode"),
				field=datos.get("anarchy:field"),
				retry_after=_segundos(respuesta.headers.get("retry-after")),
				rule=respuesta.headers.get("x-ratelimit-rule"),
				data=datos,
			)
			if respuesta.status_code not in (429, 503) or intento >= self.max_retries:
				raise error
			intento += 1
			await self._sleep(error.retry_after or 1)

	#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
	#leer

	async def me(self) -> Me:
		"""
		``GET /me``: the bot, the chats where it is and the health of its webhook.

		It has a quota per bot (``bot-read``): call it at start, not before every send.
		"""
		return Me.from_dict(await self._request("GET", "/me"))

	async def thread(self, thread_id: str) -> Thread:
		"""
		``GET /threads/:threadId``: a chat where the bot is.

		:param thread_id: The chat id.
		"""
		datos = await self._request("GET", f"/threads/{_segmento(thread_id)}")
		return Thread.from_dict(datos.get("thread"))

	async def message(self, thread_id: str, message_id: str) -> Message:
		"""
		``GET /threads/:threadId/messages/:messageId``: a message the bot can read.

		Its own messages, always; others, only what it could receive as an event in the last 24 h.

		:param thread_id: The chat id.
		:param message_id: The message id.
		"""
		datos = await self._request("GET", f"/threads/{_segmento(thread_id)}/messages/{_segmento(message_id)}")
		return Message.from_dict(datos.get("message"), thread_id)

	#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
	#mandar

	async def _post_message(self, thread_id: str, cuerpo: dict[str, Any], idempotency_key: str | None) -> Message:
		#la misma clave en cada reintento: no publica dos veces
		clave = idempotency_key or uuid.uuid4().hex
		datos = await self._request("POST", f"/threads/{_segmento(thread_id)}/messages", body=cuerpo, idempotency_key=clave)
		return Message.from_dict(datos.get("message"), thread_id)

	async def send(
		self,
		thread_id: str,
		content: str,
		*,
		buttons: Sequence[Button | Mapping[str, str]] | None = None,
		reply_to: str | None = None,
		idempotency_key: str | None = None,
	) -> Message:
		"""
		Sends a text (1 to 2000 characters) with up to 5 buttons.

		:param thread_id: The chat id.
		:param content: The text.
		:param buttons: Up to 5 :class:`Button` (or ``{"id": ..., "label": ...}``).
		:param reply_to: The id of the message to quote.
		:param idempotency_key: 1 to 64 of ``A-Z a-z 0-9 _ -``; generated if not given. The same key in 10 minutes does not publish again.
		"""
		cuerpo: dict[str, Any] = {"content": content}
		if buttons:
			cuerpo["buttons"] = [_boton(boton) for boton in buttons]
		if reply_to:
			cuerpo["replyMessageId"] = reply_to
		return await self._post_message(thread_id, cuerpo, idempotency_key)

	async def upload_image(self, data: bytes) -> str:
		"""
		``POST /media``: uploads an image for the chat and returns its ``media.url``.

		:param data: The bytes of a PNG, JPEG, WebP or GIF of up to 512 KB (never a URL).
		"""
		datos = await self._request("POST", "/media", content=data)
		return str((datos.get("media") or {}).get("url") or "")

	async def send_photo(self, thread_id: str, image: bytes | str, *, reply_to: str | None = None, idempotency_key: str | None = None) -> Message:
		"""
		Sends a photo alone (no text or buttons: for that, an embed).

		:param thread_id: The chat id.
		:param image: The image bytes (uploaded first) or a ``media.url`` from :meth:`upload_image`.
		:param reply_to: The id of the message to quote.
		:param idempotency_key: See :meth:`send`.
		"""
		url = await self.upload_image(image) if isinstance(image, bytes) else image
		cuerpo: dict[str, Any] = {"image": url}
		if reply_to:
			cuerpo["replyMessageId"] = reply_to
		return await self._post_message(thread_id, cuerpo, idempotency_key)

	async def send_embed(
		self,
		thread_id: str,
		embed: Embed,
		*,
		content: str | None = None,
		buttons: Sequence[Button | Mapping[str, str]] | None = None,
		reply_to: str | None = None,
		idempotency_key: str | None = None,
	) -> Message:
		"""
		Sends an embed (a card), with optional text and buttons. Apps without embeds see a text summary.

		:param thread_id: The chat id.
		:param embed: The card; if its ``image`` is bytes, it is uploaded first.
		:param content: Text above the card.
		:param buttons: Up to 5 buttons.
		:param reply_to: The id of the message to quote.
		:param idempotency_key: See :meth:`send`.
		"""
		if isinstance(embed.image, bytes):
			embed = Embed(**{**embed.__dict__, "image": await self.upload_image(embed.image)})
		cuerpo: dict[str, Any] = {"embed": embed.to_dict()}
		if content:
			cuerpo["content"] = content
		if buttons:
			cuerpo["buttons"] = [_boton(boton) for boton in buttons]
		if reply_to:
			cuerpo["replyMessageId"] = reply_to
		return await self._post_message(thread_id, cuerpo, idempotency_key)

	async def edit(self, thread_id: str, message_id: str, *, content: str | None = None, remove_buttons: bool | Iterable[str] | None = None) -> Message:
		"""
		Edits a message of the bot: its text (within 15 minutes) and/or removes buttons (always).

		:param thread_id: The chat id.
		:param message_id: The message id.
		:param content: The new text (``edit_window_closed`` after 15 minutes).
		:param remove_buttons: ``True`` for all, or the ids to remove. Buttons are never added.
		"""
		cuerpo: dict[str, Any] = {}
		if content is not None:
			cuerpo["content"] = content
		if remove_buttons is not None and remove_buttons is not False:
			cuerpo["removeButtons"] = True if remove_buttons is True else list(remove_buttons)
		if not cuerpo:
			raise ValueError("Give content and/or remove_buttons")
		datos = await self._request("PATCH", f"/threads/{_segmento(thread_id)}/messages/{_segmento(message_id)}", body=cuerpo)
		return Message.from_dict(datos.get("message"), thread_id)

	async def delete(self, thread_id: str, message_id: str) -> None:
		"""
		Deletes a message of the bot (only its own).

		:param thread_id: The chat id.
		:param message_id: The message id.
		"""
		await self._request("DELETE", f"/threads/{_segmento(thread_id)}/messages/{_segmento(message_id)}")

	#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
	#el perfil

	async def update_profile(self, **changes: Any) -> dict[str, Any]:
		"""
		``PATCH /me``: changes the profile and returns ``{"bot": ..., "profile": ...}``. What is not given does not change.

		:param changes: ``name`` (up to 32), ``status`` (the text over its seat, up to 40; ``None`` removes it),
			``command_prefix`` (1 to 3 of ``! $ % & * + - = ~ > ;``), ``bio`` (rich text: ``[B]``, ``[C]``, ``[IMG=refId]``),
			``background_color``, ``accent_color`` (``#RRGGBB``), ``cover_animation`` (``none``, ``slow``, ``blur``),
			``cover`` (only ``None``, removes it) and ``gallery`` (``[{"refId": ..., "caption": ...}]``, the new order).
		"""
		desconocidos = sorted(set(changes) - set(PROFILE_FIELDS))
		if desconocidos:
			raise TypeError(f"Unknown profile fields: {', '.join(desconocidos)}")
		return await self._request("PATCH", "/me", body={PROFILE_FIELDS[nombre]: valor for nombre, valor in changes.items()})

	async def get_profile(self) -> dict[str, Any]:
		"""The profile (``PATCH /me`` with nothing to change; it counts for ``bot-profile``)."""
		return dict((await self._request("PATCH", "/me", body={})).get("profile") or {})

	async def set_icon(self, data: bytes) -> dict[str, Any]:
		"""
		``PUT /me/icon``: changes the photo.

		:param data: PNG, JPEG, WebP or GIF bytes, up to 512 KB.
		"""
		return await self._request("PUT", "/me/icon", content=data)

	async def set_cover(self, data: bytes) -> dict[str, Any]:
		"""
		``PUT /me/cover``: changes the profile cover.

		:param data: PNG, JPEG, WebP or GIF bytes, up to 512 KB.
		"""
		return await self._request("PUT", "/me/cover", content=data)

	async def remove_cover(self) -> dict[str, Any]:
		"""Removes the profile cover."""
		return await self.update_profile(cover=None)

	async def add_gallery_image(self, data: bytes) -> dict[str, Any]:
		"""
		``POST /me/gallery``: adds an image at the end of the gallery (up to 50). ``added.refId`` goes in the bio as ``[IMG=refId]``.

		:param data: PNG, JPEG, WebP or GIF bytes, up to 512 KB.
		"""
		return await self._request("POST", "/me/gallery", content=data)

	#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
	#las salas en vivo (solo el bot de comunidad)

	async def live_rooms(self) -> list[LiveRoom]:
		"""The live voice and video rooms of the community (community bot)."""
		datos = await self._request("GET", "/live-rooms")
		return [LiveRoom.from_dict(sala) for sala in datos.get("roomList") or []]

	async def join_room(self, thread_id: str) -> LiveGrant:
		"""
		A LiveKit grant to enter a live room and publish the microphone (community bot, up to 3 rooms).

		:param thread_id: The room chat id.
		"""
		return LiveGrant.from_dict(await self._request("POST", f"/live-rooms/{_segmento(thread_id)}/join"))

	async def leave_room(self, thread_id: str) -> None:
		"""
		Leaves a live room (community bot).

		:param thread_id: The room chat id.
		"""
		await self._request("POST", f"/live-rooms/{_segmento(thread_id)}/leave")

	#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
	#el webhook

	async def test_event(self) -> dict[str, Any]:
		"""``POST /events/test``: sends a ``ping`` event to the bot and returns ``{"event": ..., "delivery": ...}``."""
		return await self._request("POST", "/events/test")

	async def webhook_failures(self, limit: int | None = None) -> list[dict[str, Any]]:
		"""
		The webhook deliveries that failed in the last 24 h, newest first.

		:param limit: Up to 50 (20 by default).
		"""
		params = {"limit": str(limit)} if limit else None
		datos = await self._request("GET", "/webhook/failures", params=params)
		return list(datos.get("failureList") or [])

	#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
	#los eventos por consulta

	def _cargar_cursor(self) -> None:
		if self.cursor is None and self.cursor_file and self.cursor_file.exists():
			self.cursor = self.cursor_file.read_text(encoding="utf-8").strip() or None

	def _guardar_cursor(self) -> None:
		if self.cursor_file and self.cursor is not None:
			self.cursor_file.write_text(self.cursor, encoding="utf-8")

	async def events(self, *, after: str | None = None, wait: int = 25, limit: int | None = None, types: Iterable[str] | None = None) -> AsyncIterator[Event]:
		"""
		The events of a bot without webhook, forever (until :meth:`stop`), with a long poll.

		The cursor advances (and is saved in ``cursor_file``) after the events of a page are handled.
		Errors are retried, except a wrong token (401) or a bot with webhook (409).

		:param after: Where to start: ``"0"`` for everything kept (24 h), ``None`` for the saved cursor or the newest.
		:param wait: Seconds of long poll (0 to 25).
		:param limit: Events per page (up to 100).
		:param types: Only these event types.
		"""
		if after is not None:
			self.cursor = after
		self._cargar_cursor()
		self._running = True
		while self._running:
			inicio = time.monotonic()
			params = {"wait": str(wait)}
			if self.cursor:
				params["after"] = self.cursor
			if limit:
				params["limit"] = str(limit)
			if types:
				params["types"] = ",".join(types)
			try:
				pagina = await self._request("GET", "/events", params=params)
			except AnarchyError as exc:
				if exc.error == "invalid_cursor":
					#el cursor va por delante de la cola: desde lo más nuevo
					self.cursor = None
					continue
				if exc.status in (401, 409):
					raise
				log.warning(f"[anarchy] no se pudieron leer los eventos: {exc}")
				await self._sleep(5)
				continue
			if pagina.get("missed"):
				log.warning("[anarchy] se perdieron eventos (vencieron o pasaron del tope de la cola)")
			eventos = pagina.get("eventList") or []
			for datos in eventos:
				yield Event.from_dict(datos)
			if pagina.get("cursor") is not None:
				self.cursor = str(pagina["cursor"])
				self._guardar_cursor()
			#vacía al instante pese a la espera: el servidor está lleno de esperas
			if not eventos and self._running and time.monotonic() - inicio < 1:
				await self._sleep(1 + random.random())

	def stop(self) -> None:
		"""Stops :meth:`events` and :meth:`run` after the current page."""
		self._running = False

	#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
	#los manejadores

	def on(self, *types: str) -> Callable[[H], H]:
		"""
		Registers a handler for event types (``message``, ``interaction``, ``thread.added``...); without types, for all.

		:param types: The event types.
		"""
		def registrar(funcion: H) -> H:
			for tipo in types or ("*",):
				self._handlers.setdefault(tipo, []).append(funcion)
			return funcion
		return registrar

	def command(self, *names: str, staff_only: bool = False) -> Callable[[H], H]:
		"""
		Registers a command (the API already splits it with the bot prefix: ``event.command``). Edited messages do not run it again.

		:param names: The command names, without prefix.
		:param staff_only: Only for the Agent, leaders and curators (``author.role``).
		"""
		def registrar(funcion: H) -> H:
			for nombre in names:
				self._commands[nombre.lower()] = _Comando(funcion, staff_only)
			return funcion
		return registrar

	async def dispatch(self, event: Event) -> None:
		"""
		Runs the handlers of an event (useful with webhooks). A failing handler is logged and does not stop the rest.

		:param event: The event.
		"""
		manejadores = [*self._handlers.get(event.type, []), *self._handlers.get("*", [])]
		if event.type == "message" and event.command:
			comando = self._commands.get(event.command.name.lower())
			if comando and (not comando.staff_only or (event.author is not None and event.author.is_staff)):
				manejadores.append(comando.handler)
		for manejador in manejadores:
			try:
				await manejador(event)
			except Exception as exc:
				log.error(f"[anarchy] {getattr(manejador, '__name__', manejador)} falló con {event.type}: {type(exc).__name__}: {exc}")

	async def run(self, *, after: str | None = None, wait: int = 25, types: Iterable[str] | None = None) -> None:
		"""
		Checks the token (``GET /me``, kept in ``info``) and dispatches the events until :meth:`stop`.

		:param after: See :meth:`events`.
		:param wait: See :meth:`events`.
		:param types: See :meth:`events`.
		:raises AnarchyError: ``webhook_mode`` if the bot has a webhook (remove it to poll), ``invalid_token``...
		"""
		self.info = await self.me()
		if self.info.bot.events_mode == "webhook":
			raise AnarchyError(409, "webhook_mode", "This bot receives events by webhook; remove the webhook to poll")
		log.info(f"[anarchy] {self.info.bot.name} en {len(self.info.thread_ids)} chats; esperando eventos")
		async for evento in self.events(after=after, wait=wait, types=types):
			await self.dispatch(evento)


__all__ = ["API", "AnarchyBot", "image_type"]
