"""Lo que AltAmino añadió a la app y no está en el código publicado de su servidor: los cosméticos
del perfil (color del nombre y efecto), el color de los títulos, las insignias, los personajes de
chat (para rol), las notas y la música del perfil, el modo RPG de los chats y los mensajes de ver una vez.

Las rutas salen de la app (el paquete com.altamino.compat del APK) y están probadas en vivo; en el
cliente global (get_global_client) van a las rutas globales, como el resto.
"""
from __future__ import annotations

from base64 import b64encode
from time import time
from typing import Any, IO

from zarpa.api.base import AsyncBaseClass
from zarpa.objects import resp
from zarpa.utils import exceptions


def _bytes(file: bytes | IO[Any]) -> bytes:
	if isinstance(file, (bytes, bytearray)):
		return bytes(file)
	if hasattr(file, "read"):
		return bytes(file.read())
	raise exceptions.UnsupportedArgumentType(f"file: {type(file)}")


class AltAminoExtrasModule(AsyncBaseClass):
	comId: str | int | None

	#cosméticos: color del nombre y efecto de perfil

	async def get_cosmetics(self) -> dict[str, Any]:
		"""
		The cosmetics of the account here: ``nameStyle`` (``{"colors": [...]}``), ``profileEffect``,
		the ``effectCatalog`` with the effects that can be used, whether they are free
		(``effectsFree``, ``presetsFree``) and, in a community, the ``global`` ones (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/cosmetics/me")).json()).get("cosmetics") or {}

	async def set_name_color(self, colors: list[str] | None) -> dict[str, Any]:
		"""
		Change the color of the name: one color, or two for a gradient (``["#FF8A3D", "#3DA5FF"]``);
		None goes back to the normal color. Without AltAmino+ only the colors of the app presets
		are allowed (tested live).
		"""
		data = {"nameStyle": {"colors": colors} if colors else None}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/cosmetics/me", data)).json()

	async def set_profile_effect(self, effectId: str | None) -> dict[str, Any]:
		"""
		Put an effect on the profile (an ``effectId`` of ``get_cosmetics()["effectCatalog"]``), or
		remove it with None. The effects of the store must be bought first with
		``buy_profile_effect`` (tested live).
		"""
		data = {"profileEffect": {"effectId": effectId} if effectId else None}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/cosmetics/me", data)).json()

	async def buy_profile_effect(self, effectId: str) -> dict[str, Any]:
		"""
		Buy an effect of the store (``get_cosmetics()["storeEffects"]``, with its ``price``); it spends coins.

		Not tested live: it spends coins.
		"""
		return await (await self.req.make_async_request("POST", f"/g/s/cosmetics/effects/{effectId}/purchase", {"timestamp": int(time() * 1000)})).json()

	#color de los títulos (staff)

	async def get_title_colors(self) -> dict[str, Any]:
		"""The titles of the community with a name color (``titleList``) and ``canManage`` (tested live)."""
		return await (await self.req.make_async_request("GET", f"/x{self.comId}/s/title-name-color")).json()

	async def set_title_color(self, title: str, colors: list[str] | None) -> dict[str, Any]:
		"""
		Give a name color to everyone with a title (one color, or two for a gradient); None
		removes it. For the staff. Answers the new ``titleList`` (tested live).
		"""
		data = {"title": title, "nameStyle": {"colors": colors} if colors else None}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/title-name-color", data)).json()

	#roles cosméticos (staff): solo cambian cómo se ve el nombre, no dan poderes

	async def get_cosmetic_roles(self) -> list[dict[str, Any]]:
		"""
		The cosmetic roles of the community (``roleId``, ``name``, ``colors``, ``position``).
		They only change how the name looks; the one with the highest position gives the color.
		The app has them, but today the server answers ``UnsupportedService`` ("It will be
		implemented later"): they will work when AltAmino turns them on.

		Not tested live: AltAmino answers ``UnsupportedService`` for now (2026-12).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/cosmetic-role")).json()).get("roleList") or []

	def _cosmetic_role(self, name: str, colors: list[str], position: int) -> dict[str, Any]:
		#la app no deja posiciones fuera de 0-1000
		return {"name": name, "colors": colors, "position": max(0, min(1000, position))}

	async def create_cosmetic_role(self, name: str, colors: list[str], position: int = 0) -> dict[str, Any]:
		"""
		Create a cosmetic role (staff). See ``get_cosmetic_roles``.

		Not tested live: AltAmino does not have cosmetic roles yet (2026-12).

		**Parameters**
		- name : Its name.
		- colors : One color, or two for a gradient (``["#722F37"]``).
		- position : 0 to 1000; the highest role of a member gives the color.
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/cosmetic-role", self._cosmetic_role(name, colors, position))).json()

	async def edit_cosmetic_role(self, roleId: str, name: str, colors: list[str], position: int = 0) -> dict[str, Any]:
		"""
		Change a cosmetic role (everything is sent again, like in the app). See ``get_cosmetic_roles``.

		Not tested live: AltAmino does not have cosmetic roles yet (2026-12).
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/cosmetic-role/{roleId}", self._cosmetic_role(name, colors, position))).json()

	async def delete_cosmetic_role(self, roleId: str) -> dict[str, Any]:
		"""
		Delete a cosmetic role. See ``get_cosmetic_roles``.

		Not tested live: AltAmino does not have cosmetic roles yet (2026-12).
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/cosmetic-role/{roleId}")).json()

	async def set_member_cosmetic_roles(self, userId: str, roleIds: list[str]) -> dict[str, Any]:
		"""
		Give a member its cosmetic roles (up to 5; an empty list removes them). It replaces the
		ones it had. See ``get_cosmetic_roles``.

		Not tested live: AltAmino does not have cosmetic roles yet (2026-12).
		"""
		if len(roleIds) > 5:
			raise exceptions.WrongType("A member can have up to 5 cosmetic roles.")
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{userId}/cosmetic-role", {"roleIds": roleIds})).json()

	#insignias del perfil (globales)

	async def get_profile_badges(self) -> dict[str, Any]:
		"""
		The badges of the account: the ``selection`` (``{"kind": "none"}``...), the
		``effectiveBadge``, the ``grantedBadges`` and the ``catalog`` (tested live).
		"""
		return (await (await self.req.make_async_request("GET", "/g/s/profile-badge/me")).json()).get("badgeState") or {}

	async def select_profile_badge(self, kind: str, **selection: Any) -> dict[str, Any]:
		"""
		Choose the badge shown on the profile. ``kind`` is the type (``"none"`` to show none) and
		the rest goes as it is (for example, the ID of one of ``grantedBadges``) (tested live with "none").
		"""
		data = {"kind": kind, **selection}
		return await (await self.req.make_async_request("POST", "/g/s/profile-badge/select", data)).json()

	#personajes de chat (rol)

	async def get_personas(self) -> list[dict[str, Any]]:
		"""The chat characters of the account here (``personaId``, ``name``, ``bio``, ``icon``...) (tested live)."""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat-persona")).json()).get("personaList") or []

	async def get_persona(self, personaId: str) -> dict[str, Any]:
		"""One chat character (tested live)."""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat-persona/{personaId}")).json()
		return data.get("persona") or data

	def _persona(self, name: str, bio: str, attributes: dict[str, str] | None, icon: str | None, wikiId: str | None) -> dict[str, Any]:
		data: dict[str, Any] = {"name": name, "bio": bio, "attributes": [{"name": k, "value": v} for k, v in (attributes or {}).items()]}
		if icon: data["icon"] = icon
		if self.comId and str(self.comId) != "0": data["ndcId"] = int(self.comId)
		if wikiId: data["wiki"] = {"ndcId": int(self.comId or 0), "itemId": wikiId}
		return data

	async def create_persona(self, name: str, bio: str = "", attributes: dict[str, str] | None = None,
	                         icon: str | None = None, wikiId: str | None = None) -> dict[str, Any]:
		"""
		Create a chat character to speak as it in role chats (AltAmino allows 20) (tested live).

		**Parameters**
		- name : Its name.
		- bio : Its description.
		- attributes : Its sheet, like ``{"Race": "Elf", "Age": "120"}``.
		- icon : Link of its picture (``upload_media``).
		- wikiId : A wiki of the community with more about it.
		"""
		data = await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat-persona", self._persona(name, bio, attributes, icon, wikiId))).json()
		return data.get("persona") or data

	async def edit_persona(self, personaId: str, name: str, bio: str = "", attributes: dict[str, str] | None = None,
	                       icon: str | None = None, wikiId: str | None = None) -> dict[str, Any]:
		"""Change a chat character (everything is sent again, like in the app) (tested live)."""
		data = await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat-persona/{personaId}", self._persona(name, bio, attributes, icon, wikiId))).json()
		return data.get("persona") or data

	async def delete_persona(self, personaId: str) -> dict[str, Any]:
		"""Delete a chat character (tested live)."""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/chat-persona/{personaId}")).json()

	async def send_message_as_persona(self, chatId: str, message: str, personaId: str, replyId: str | None = None) -> resp.Message:
		"""
		Send a message as one of the characters of the account. The app allows it in private
		chats and in chats with the RPG mode on (``set_rpg_mode``) (tested live).
		"""
		data: dict[str, Any] = {"type": 0, "content": message, "clientRefId": int(time() / 10 % 1000000000),
		                        "extensions": {"altaminoPersona": {"personaId": personaId}}, "timestamp": int(time() * 1000)}
		if replyId: data["replyMessageId"] = replyId
		return resp.Message((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/message", data)).json()).get("message") or {})

	async def set_rpg_mode(self, chatId: str, enabled: bool = True) -> dict[str, Any]:
		"""
		Turn on or off the RPG mode of a chat, where members can speak as their characters (for
		its host). Answers ``{"threadId", "rpgMode"}`` (tested live).
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/rpg-mode", {"enabled": enabled})).json()

	#nota del perfil

	async def get_profile_note(self) -> dict[str, Any] | None:
		"""The note of the profile (``text``, ``border``, ``expiresAt``), or None (tested live)."""
		note: dict[str, Any] | None = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/profile-note")).json()).get("note")
		return note

	async def set_profile_note(self, text: str | None, hours: int = 0, gold: bool = False) -> dict[str, Any]:
		"""
		Put a short note on the profile, like a status; None or "" removes it (tested live).

		**Parameters**
		- text : The note.
		- hours : Hours until it disappears (0: it stays).
		- gold : With a gold border.
		"""
		note: dict[str, Any] | None = None
		if text:
			note = {"text": text, "border": "gold" if gold else "none"}
			if hours > 0:
				note["hours"] = hours
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/profile-note", {"note": note})).json()

	#música del perfil

	async def get_profile_music(self, userId: str | None = None) -> dict[str, Any] | None:
		"""
		The song of a profile, or None. AltAmino can show it but does not let it be chosen yet
		(setting it answers ``UnsupportedService``) (tested live).
		"""
		music: dict[str, Any] | None = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile/{userId or self.userId}/music")).json()).get("music")
		return music

	#mensajes de ver una vez

	async def send_view_once(self, chatId: str, file: bytes | IO[Any], video: bool = False,
	                         caption: str | None = None, replyId: str | None = None) -> dict[str, Any]:
		"""
		Send an image (or a video) that can be opened only once, in a private chat of two
		(in a group it answers "This chat has no recipient"). The ID to open it is in
		``["message"]["extensions"]["viewOnceId"]`` (tested live).

		**Parameters**
		- file : The bytes of the image or video, or the file opened in binary mode.
		- video : True if it is a video.
		- caption : A text with it.
		- replyId : ID of a message to answer.
		"""
		data: dict[str, Any] = {"video": video, "clientRefId": int(time() / 10 % 1000000000), "data": b64encode(_bytes(file)).decode()}
		if caption: data["caption"] = caption
		if replyId: data["replyMessageId"] = replyId
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/view-once", data)).json()

	async def open_view_once(self, viewOnceId: str) -> dict[str, Any]:
		"""
		Open a view-once message sent to the account: the bytes come in base64 in ``media``. It can
		be done only once, then it answers 410 (tested live).
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/view-once/{viewOnceId}/open", {})).json()

	async def preview_view_once(self, viewOnceId: str) -> dict[str, Any]:
		"""See a view-once message the account sent (``media`` in base64, ``mimeType``) without spending it (tested live)."""
		return await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/view-once/{viewOnceId}/preview")).json()
