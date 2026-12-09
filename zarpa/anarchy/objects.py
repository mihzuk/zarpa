"""Los objetos de la API de bots de Anarchy: lo que llega (eventos, mensajes, el bot) y lo que se
manda (botones y embeds).

Los nombres son los de la API pasados a snake_case (messageId -> message_id). Cada objeto guarda
además el JSON original en ``raw``: la API solo crece y puede traer campos nuevos.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

#los roles de la comunidad que trae author.role
AGENT = 100
LEADER = 101
CURATOR = 102
STAFF_ROLES = frozenset({AGENT, LEADER, CURATOR})


def _texto(valor: Any) -> str | None:
	return None if valor is None else str(valor)


def _dict(valor: Any) -> dict[str, Any]:
	return valor if isinstance(valor, dict) else {}


def _entero(valor: Any) -> int | None:
	return valor if isinstance(valor, int) and not isinstance(valor, bool) else None


#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
#lo que se manda

@dataclass(frozen=True)
class Button:
	"""
	A button under a bot message. A tap arrives as an ``interaction`` event with ``button_id``.

	:param id: Letters, digits, ``_`` or ``-``, up to 32 characters.
	:param label: Up to 40 characters.
	"""
	id: str
	label: str

	def to_dict(self) -> dict[str, str]:
		"""The JSON the API expects."""
		return {"id": self.id, "label": self.label}


@dataclass(frozen=True)
class EmbedField:
	"""
	A field of an embed.

	:param name: Up to 100 characters.
	:param value: Up to 500 characters.
	:param inline: Side by side with the next inline field.
	"""
	name: str
	value: str
	inline: bool = False

	def to_dict(self) -> dict[str, Any]:
		"""The JSON the API expects."""
		datos: dict[str, Any] = {"name": self.name, "value": self.value}
		if self.inline:
			datos["inline"] = True
		return datos


@dataclass
class Embed:
	"""
	A card under the message text. At least one of ``title``, ``description``, ``fields`` or ``image``.

	:param title: Up to 256 characters.
	:param description: Up to 2000 characters, with line breaks.
	:param url: https only; tapping the title opens it.
	:param color: ``#RRGGBB``, the bar of the card.
	:param author: Up to 100 characters.
	:param footer: Up to 200 characters.
	:param fields: Up to 10 fields.
	:param image: A ``media.url`` from :meth:`AnarchyBot.upload_image`, or the image bytes (they are uploaded when sending).
	"""
	title: str | None = None
	description: str | None = None
	url: str | None = None
	color: str | None = None
	author: str | None = None
	footer: str | None = None
	fields: list[EmbedField] = field(default_factory=list)
	image: str | bytes | None = None

	def to_dict(self) -> dict[str, Any]:
		"""The JSON the API expects (the image must already be a URL)."""
		datos: dict[str, Any] = {}
		for nombre in ("title", "description", "url", "color"):
			valor = getattr(self, nombre)
			if valor is not None:
				datos[nombre] = valor
		if self.author is not None:
			datos["author"] = {"name": self.author}
		if self.footer is not None:
			datos["footer"] = {"text": self.footer}
		if self.fields:
			datos["fields"] = [campo.to_dict() for campo in self.fields]
		if isinstance(self.image, bytes):
			raise ValueError("Upload the embed image first (AnarchyBot.send_embed does it for you)")
		if self.image is not None:
			datos["image"] = self.image
		return datos


#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
#lo que llega

@dataclass(frozen=True)
class User:
	"""Who tapped a button or entered a live room."""
	uid: str
	nickname: str | None

	@classmethod
	def from_dict(cls, datos: Any) -> User:
		datos = _dict(datos)
		return cls(uid=str(datos.get("uid") or ""), nickname=_texto(datos.get("nickname")))


@dataclass(frozen=True)
class Author:
	"""
	The author of a message.

	:param role: The role in the community: 100 Agent, 101 leader, 102 curator; ``None`` if not a member.
	:param level: The level in the community, 0 when unknown.
	"""
	uid: str
	nickname: str | None
	role: int | None
	level: int

	@property
	def is_staff(self) -> bool:
		"""Agent, leader or curator of the community."""
		return self.role in STAFF_ROLES

	@classmethod
	def from_dict(cls, datos: Any) -> Author:
		datos = _dict(datos)
		return cls(
			uid=str(datos.get("uid") or ""),
			nickname=_texto(datos.get("nickname")),
			role=_entero(datos.get("role")),
			level=_entero(datos.get("level")) or 0,
		)


@dataclass(frozen=True)
class Command:
	"""
	A command already split with the bot prefix: ``!play lofi`` -> name ``play``, args ``["lofi"]``, text ``lofi``.
	"""
	name: str
	args: list[str]
	text: str

	@classmethod
	def from_dict(cls, datos: Any) -> Command | None:
		if not isinstance(datos, dict) or not datos.get("name"):
			return None
		return cls(
			name=str(datos["name"]),
			args=[str(arg) for arg in datos.get("args") or []],
			text=str(datos.get("text") or ""),
		)


@dataclass(frozen=True)
class Message:
	"""
	A chat message: from an event, from :meth:`AnarchyBot.message` or the one the bot sent.

	``own`` is ``True`` for the bot's own messages. ``buttons``, ``image`` and ``embed`` only come in
	the bot's own messages.
	"""
	message_id: str
	thread_id: str | None
	content: str | None
	created_time: str | None
	author: Author | None
	mentions: list[str]
	reply_message_id: str | None
	edited_time: str | None
	own: bool
	buttons: list[Button]
	raw: dict[str, Any]

	@classmethod
	def from_dict(cls, datos: Any, thread_id: str | None = None) -> Message:
		datos = _dict(datos)
		extensiones = _dict(datos.get("extensions"))
		bot = _dict(extensiones.get("bot"))
		botones = datos.get("buttons") if "buttons" in datos else bot.get("buttons")
		return cls(
			message_id=str(datos.get("messageId") or ""),
			thread_id=_texto(datos.get("threadId")) or thread_id,
			content=_texto(datos.get("content")),
			created_time=_texto(datos.get("createdTime")),
			author=Author.from_dict(datos["author"]) if isinstance(datos.get("author"), dict) else None,
			mentions=[str(mencion) for mencion in datos.get("mentions") or []],
			reply_message_id=_texto(datos.get("replyMessageId")),
			edited_time=_texto(datos.get("editedTime") or extensiones.get("editedTime")),
			own=bool(datos.get("own", bool(bot))),
			buttons=[Button(str(b.get("id")), str(b.get("label"))) for b in botones or [] if isinstance(b, dict)],
			raw=datos,
		)


@dataclass(frozen=True)
class Event:
	"""
	An event from ``GET /events`` or from a webhook.

	Every event has ``type``, ``event_id``, ``event_time`` and ``bot_id``; the rest depends on the type:

	- ``message`` / ``message.edited``: ``message``, ``trigger`` (``command``, ``mention``, ``reply`` or ``None``) and ``command``.
	- ``message.deleted``: ``message_id``.
	- ``interaction``: ``message_id``, ``button_id``, ``label`` and ``user``.
	- ``room.join`` / ``room.leave`` / ``room.speaker``: ``user`` and ``speaker``.
	- ``room.kicked``: ``retry_after``. ``room.ready`` and ``room.end``: only the room.
	- ``thread.added``: ``thread_title``. ``thread.removed``: only the chat.
	- ``ping``: no chat.

	Unknown types and fields can appear: they are kept in ``raw``.
	"""
	type: str
	event_id: str
	event_time: str | None
	bot_id: str | None
	thread_id: str | None
	ndc_id: int | None
	message: Message | None
	trigger: str | None
	command: Command | None
	message_id: str | None
	button_id: str | None
	label: str | None
	user: User | None
	speaker: bool | None
	retry_after: int | None
	thread_title: str | None
	raw: dict[str, Any]

	@property
	def author(self) -> Author | None:
		"""The author of the message (``message`` and ``message.edited``)."""
		return self.message.author if self.message else None

	@classmethod
	def from_dict(cls, datos: Any) -> Event:
		datos = _dict(datos)
		hilo = _texto(datos.get("threadId"))
		mensaje = Message.from_dict(datos["message"], hilo) if isinstance(datos.get("message"), dict) else None
		speaker = datos.get("speaker")
		return cls(
			type=str(datos.get("type") or ""),
			event_id=str(datos.get("eventId") or ""),
			event_time=_texto(datos.get("eventTime")),
			bot_id=_texto(datos.get("botId")),
			thread_id=hilo,
			ndc_id=_entero(datos.get("ndcId")),
			message=mensaje,
			trigger=_texto(datos.get("trigger")),
			command=Command.from_dict(datos.get("command")),
			message_id=_texto(datos.get("messageId")) or (mensaje.message_id if mensaje else None),
			button_id=_texto(datos.get("buttonId")),
			label=_texto(datos.get("label")),
			user=User.from_dict(datos["user"]) if isinstance(datos.get("user"), dict) else None,
			speaker=speaker if isinstance(speaker, bool) else None,
			retry_after=_entero(datos.get("retryAfter")),
			thread_title=_texto(_dict(datos.get("thread")).get("title")),
			raw=datos,
		)


@dataclass(frozen=True)
class BotInfo:
	"""
	The bot itself.

	:param kind: ``developer`` (registered in Settings › Developers) or ``community`` (created by the Agent).
	:param events_mode: ``polling`` (no webhook) or ``webhook``.
	"""
	bot_id: str
	uid: str
	name: str
	kind: str | None
	events_mode: str | None
	command_prefix: str
	ndc_id: int | None
	read_all_messages: bool
	status_text: str | None
	icon: str | None
	webhook_url: str | None
	raw: dict[str, Any]

	@classmethod
	def from_dict(cls, datos: Any) -> BotInfo:
		datos = _dict(datos)
		return cls(
			bot_id=str(datos.get("botId") or ""),
			uid=str(datos.get("uid") or ""),
			name=str(datos.get("name") or ""),
			kind=_texto(datos.get("kind")),
			events_mode=_texto(datos.get("eventsMode")),
			command_prefix=str(datos.get("commandPrefix") or "!"),
			ndc_id=_entero(datos.get("ndcId")),
			read_all_messages=bool(datos.get("readAllMessages")),
			status_text=_texto(datos.get("statusText")),
			icon=_texto(datos.get("icon")),
			webhook_url=_texto(datos.get("webhookUrl")),
			raw=datos,
		)


@dataclass(frozen=True)
class Thread:
	"""
	A public chat where the bot is.

	:param added_time: ``None`` when a community bot is there only because of the live room.
	"""
	thread_id: str
	ndc_id: int | None
	title: str | None
	icon: str | None
	added_time: str | None

	@classmethod
	def from_dict(cls, datos: Any) -> Thread:
		datos = _dict(datos)
		return cls(
			thread_id=str(datos.get("threadId") or ""),
			ndc_id=_entero(datos.get("ndcId")),
			title=_texto(datos.get("title")),
			icon=_texto(datos.get("icon")),
			added_time=_texto(datos.get("addedTime")),
		)


@dataclass(frozen=True)
class Me:
	"""
	``GET /me``: the bot, its chats and the health of its webhook.

	:param thread_ids: Every chat where the bot was added.
	:param threads: The chats that still allow bots (up to 200), with title and icon.
	:param webhook: The webhook health (``paused``, ``failureStreak``...), ``None`` without webhook.
	"""
	bot: BotInfo
	thread_ids: list[str]
	threads: list[Thread]
	webhook: dict[str, Any] | None
	raw: dict[str, Any]

	@classmethod
	def from_dict(cls, datos: Any) -> Me:
		datos = _dict(datos)
		webhook = datos.get("webhook")
		return cls(
			bot=BotInfo.from_dict(datos.get("bot")),
			thread_ids=[str(hilo) for hilo in datos.get("threadIds") or []],
			threads=[Thread.from_dict(hilo) for hilo in datos.get("threadList") or []],
			webhook=webhook if isinstance(webhook, dict) else None,
			raw=datos,
		)


@dataclass(frozen=True)
class LiveRoom:
	"""A live voice or video room of the bot's community."""
	thread_id: str
	title: str | None
	channel_type: str | None
	participant_count: int
	joined: bool

	@classmethod
	def from_dict(cls, datos: Any) -> LiveRoom:
		datos = _dict(datos)
		return cls(
			thread_id=str(datos.get("threadId") or ""),
			title=_texto(datos.get("title")),
			channel_type=_texto(datos.get("channelType")),
			participant_count=_entero(datos.get("participantCount")) or 0,
			joined=bool(datos.get("joined")),
		)


@dataclass(frozen=True)
class LiveGrant:
	"""
	A LiveKit grant to connect to a live room and publish the microphone (valid for 60 s).

	Connect with any LiveKit SDK using ``url`` and ``token``; publish audio after the ``room.ready`` event.
	"""
	url: str
	token: str
	identity: str

	@classmethod
	def from_dict(cls, datos: Any) -> LiveGrant:
		datos = _dict(datos)
		return cls(url=str(datos.get("url") or ""), token=str(datos.get("token") or ""), identity=str(datos.get("identity") or ""))


__all__ = [
	"AGENT", "Author", "BotInfo", "Button", "CURATOR", "Command", "Embed", "EmbedField", "Event", "LEADER", "LiveGrant",
	"LiveRoom", "Me", "Message", "STAFF_ROLES", "Thread", "User",
]
