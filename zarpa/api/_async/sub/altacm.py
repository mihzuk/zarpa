from __future__ import annotations
from typing import Any, IO
from time import time
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import args, resp
from zarpa.utils import exceptions


class AltACMModule(AsyncBaseClass):
	comId: str | int | None
	

	async def unpromote_user(self, userId: str) -> dict[str, Any]:
		"""
		Take away the staff role of a member, from the ACM (leaders and agents).

		Not tested live: only leaders and agents, and it changes the staff.
		"""
		return await (await self.req.make_async_request("DELETE",  f"/altacm/s/community/x{self.comId}/user/{userId}/promote")).json()


	async def promote_user(self, userId: str, role: int) -> dict[str, Any]:
		"""
		Make a member curator or leader from the ACM (``role``: 101 curator, 102 leader; leaders and agents).

		Not tested live: only leaders and agents, and it changes the staff.
		"""
		data = {
			"role": role,
		}
		return await (await self.req.make_async_request("POST",  f"/altacm/s/community/x{self.comId}/user/{userId}/promote", data)).json()





	async def create_community(self, name: str, aminoId: str, agentGlobalLink: str, lang: str) -> dict[str, Any]:
		"""
		Create a new community from the ACM.

		Not tested live: it creates a real community.
		"""
		data = {
			"name": name,
			"aminoId": aminoId,
			"agentGlobalLink": agentGlobalLink,
			"lang": lang
		}
		
		return await (await self.req.make_async_request("POST",  f"/altacm/s/community/create", data)).json()


	async def delete_community(self) -> dict[str, Any]:
		"""
		Delete the community from the ACM (only its agent). It cannot be undone.

		Not tested live: it cannot be undone.
		"""
		return await (await self.req.make_async_request("DELETE",  f"/altacm/s/community/x{self.comId}/destroy")).json()



	async def edit_community(
		self,
		name: str | None = None,
		tagline: str | None = None,
		aminoId: str | None = None,
		description: str | None = None,
		guidelines: str | None = None,
		icon: str | None = None,
		coverUrl: str | None = None,
		themeUrl: str | None = None,
		themeColor: str | None = None,
		themeRevision: int | None = None,
	) -> dict[str, Any]:
		"""
		Change the name, description, guidelines, icon, cover or theme of the community from the ACM (leaders and agents).

		Not tested live: only leaders and agents, and every member sees it.
		"""
		data = {
			k: v for k, v in {
				"name": name,
				"tagline": tagline,
				"aminoId": aminoId,
				"description": description,
				"guidelines": guidelines,
				"icon": icon,
				"coverUrl": coverUrl,
				"themeUrl": themeUrl,
				"themeColor": themeColor,
				"themeRevision": themeRevision,
			}.items() if v is not None
		}
		return await (await self.req.make_async_request(
			"POST",
			f"/altacm/s/community/x{self.comId}/edit",
			data
		)).json()


	async def get_moderated_communities(self, userId: str | None = None) -> list[int]:
		"""
		The IDs of the communities where someone is leader or agent; only of the account,
		unless it is of the team of AltAmino (tested live).

		**Parameters**
		- userId : ID of the User; by default, the account.
		"""
		data = await (await self.req.make_async_request("GET", f"/altacm/s/user-profile/{userId or self.userId}/moderated-communities")).json()
		return data.get("communityIdList") or []

	async def get_acm_banned_users(self, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The banned members, as the ACM shows them (only leaders and agents) (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		data = await (await self.req.make_async_request("GET", f"/altacm/s/community/x{self.comId}/user/banned?start={start}&size={size}")).json()
		return [resp.UserProfile(x) for x in data.get("userProfileList") or []]

	async def get_theme_pack(self) -> dict[str, Any]:
		"""
		The theme of the community: ``themeUrl``, ``themeRevision`` and ``themeColor``; for
		leaders (tested live).
		"""
		data = await (await self.req.make_async_request("POST", f"/altacm/s/community/x{self.comId}/theme-pack", {"timestamp": int(time() * 1000)})).json()
		return {key: data.get(key) for key in ("themeUrl", "themeRevision", "themeColor")}

	async def upload_theme_pack(self, file: bytes | IO[Any]) -> resp.MediaObject:
		"""
		Upload a theme pack of the community (the zip of the app, with its ``theme_info.json``);
		for leaders. The link is in ``mediaValue``: put it in the community with
		``edit_community(themeUrl=..., themeRevision=...)``, with the ``revision`` of its
		``theme_info.json``.

		Not tested live: only leaders and agents, and every member sees it.

		**Parameters**
		- file : The bytes of the zip, or the zip opened in binary mode.
		"""
		#el zip no es un tipo de read_media (solo imágenes y audio): se leen los bytes tal cual
		if isinstance(file, (bytes, bytearray)): content = bytes(file)
		elif hasattr(file, "read"): content = file.read()
		else: raise exceptions.UnsupportedArgumentType(f"file: {type(file)}")
		return resp.MediaObject(await (await self.req.make_async_request("POST", f"/x{self.comId}/s/media/upload/target/theme", content, headers={"Content-Type": "application/zip"})).json())

	async def get_modules_schema(self) -> dict[str, Any]:
		"""
		The modules of the community (posts, chats, catalog...), each field with its ``type``,
		``default`` and ``current`` value; for leaders (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/altacm/s/community/x{self.comId}/modules/schema")).json()).get("schema") or {}

	async def edit_modules(self, modules: dict[str, Any]) -> resp.Community:
		"""
		Turn on or off modules of the community, or change their fields; for leaders (tested live).
		Returns the community.

		**Parameters**
		- modules : For each module, True/False or the fields to change, e.g.
		  ``{"chat": {"enabled": True}}`` (the fields are in ``get_modules_schema``).
		"""
		data = {"modules": modules, "timestamp": int(time() * 1000)}
		return resp.Community((await (await self.req.make_async_request("POST", f"/altacm/s/community/x{self.comId}/modules", data)).json()).get("community") or {})

	async def edit_navigation(self, top: list[dict[str, Any]] | None = None, bottom: list[dict[str, Any]] | None = None, home: list[dict[str, Any]] | None = None) -> resp.Community:
		"""
		The menu of the community: the side panel (top and bottom) and the tabs of the home
		page; for leaders (tested live). Returns the community. The menu now is in
		``get_community_configuration()["appearance"]`` (``leftSidePanel.navigation`` level1 and
		level2, and ``homePage.navigation``).

		**Parameters**
		- top : Pages of the top of the side panel, like ``[{"id": "featured-default"}]``.
		- bottom : Pages of the bottom of the side panel.
		- home : Tabs of the home page; one can have ``"isStartPage": True``.
		"""
		data: dict[str, Any] = {"timestamp": int(time() * 1000)}
		if top is not None: data["sidepanelTopNav"] = top
		if bottom is not None: data["sidepanelBottomNav"] = bottom
		if home is not None: data["homepageNav"] = home
		return resp.Community((await (await self.req.make_async_request("POST", f"/altacm/s/community/x{self.comId}/navigation", data)).json()).get("community") or {})

	async def add_page(self, url: str, title: str | None = None, alias: str | None = None, parentId: str | None = None) -> dict[str, Any]:
		"""
		Add a page of its own to the community (a link to a post, a chat, a website...), to put
		in the menu with ``edit_navigation``; for leaders (tested live). Returns the page.

		**Parameters**
		- url : Where it goes: https://... or ndc://...
		- title : Title of the page.
		- alias : Short name.
		- parentId : ID of the page it is under.
		"""
		data = {"url": url, "originalTitle": title, "alias": alias, "parentId": parentId, "timestamp": int(time() * 1000)}
		return (await (await self.req.make_async_request("POST", f"/altacm/s/community/x{self.comId}/page", data)).json()).get("page") or {}

	async def remove_page(self, pageId: str) -> dict[str, Any]:
		"""
		Remove a page of the community (``add_page``); for leaders (tested live).

		**Parameters**
		- pageId : ID of the page.
		"""
		return await (await self.req.make_async_request("DELETE", f"/altacm/s/community/x{self.comId}/page/{pageId}")).json()
