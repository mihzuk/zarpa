from __future__ import annotations
from typing import Any, IO
from time import time
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import args, resp
from zarpa.utils import exceptions
from urllib.parse import quote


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


	#lo de la app ACM: datos, temas, ajustes, fuentes externas, comunidades amigas, revisión y avisos push

	async def get_min_info(self) -> resp.Community:
		"""
		The community with only its basic data, as the ACM app reads it.

		Not tested live: new route of the server, checked against its source.
		"""
		return resp.Community((await (await self.req.make_async_request("GET", f"/g/s-x{self.comId}/community/min-info")).json()).get("community") or {})

	async def get_main_topics(self) -> dict[str, Any]:
		"""
		The main categories of the community: ``joinedTopicIdList`` and the options,
		``topicOptionList``.

		Not tested live: new route of the server, checked against its source.
		"""
		return await (await self.req.make_async_request("GET", f"/g/s-x{self.comId}/community/main-topics")).json()

	async def set_main_topics(self, topicIds: list[int]) -> dict[str, Any]:
		"""
		Choose the main categories of the community (at most 5).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- topicIds : IDs from ``topicOptionList`` of ``get_main_topics``.
		"""
		return await (await self.req.make_async_request("POST", f"/g/s-x{self.comId}/community/main-topics", {"mainTopics": topicIds})).json()

	async def suggest_topics(self, query: str = "", language: str | None = None) -> list[dict[str, Any]]:
		"""
		Tags to add to the community, found among the public communities.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- query : What to search.
		- language : Language of the tags.
		"""
		url = f"/x{self.comId}/s/topic/suggest-topics?q={quote(query)}"
		if language: url += f"&language={language}"
		return (await (await self.req.make_async_request("GET", url)).json()).get("topicList") or []

	async def edit_settings(self, **settings: Any) -> resp.Community:
		"""
		Change the settings of the community, as the ACM app does: ``name``, ``tagline``,
		``content`` (description), ``icon``, ``promotionalMediaList``, ``endpoint``, ``joinType``
		(0 open, 1 by request, 2 closed), ``searchable``, ``primaryLanguage``, ``themePackUrl``,
		``userAddedTopicList``... Only what is given changes.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- settings : The settings to change.
		"""
		return resp.Community((await (await self.req.make_async_request("POST", f"/g/s-x{self.comId}/community/settings", settings)).json()).get("community") or {})

	async def get_external_sources(self, start: int = 0, size: int = 25) -> list[dict[str, Any]]:
		"""
		The external sources of the community (YouTube channels, subreddits, RSS feeds whose
		news are posted in it).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/g/s-x{self.comId}/external-source?start={start}&size={size}")).json()).get("externalSourceList") or []

	async def get_external_source(self, sourceId: str) -> dict[str, Any]:
		"""
		One external source of the community.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- sourceId : ID of the source.
		"""
		return (await (await self.req.make_async_request("GET", f"/g/s-x{self.comId}/external-source/{sourceId}")).json()).get("externalSource") or {}

	async def add_external_source(self, url: str, sourceType: int = 1) -> dict[str, Any]:
		"""
		Add an external source to the community.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- url : Link of the channel, subreddit or feed (``@name`` or the channel ID for YouTube,
		  ``r/name`` for Reddit).
		- sourceType : 1 YouTube, 2 Reddit, 100 RSS.
		"""
		return (await (await self.req.make_async_request("POST", f"/g/s-x{self.comId}/external-source", {"type": sourceType, "url": url})).json()).get("externalSource") or {}

	async def remove_external_source(self, sourceId: str) -> dict[str, Any]:
		"""
		Remove an external source of the community.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- sourceId : ID of the source.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s-x{self.comId}/external-source/{sourceId}")).json()

	async def remove_kindred_community(self, comId: int) -> dict[str, Any]:
		"""
		Take a community out of the leaders' choice (the friend communities shown in this one).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- comId : ID of the friend community.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s-x{self.comId}/community/kindred/{comId}")).json()

	async def reorder_kindred_communities(self, comIds: list[int]) -> dict[str, Any]:
		"""
		The order of the leaders' choice (all the friend communities that can be seen).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- comIds : IDs of the friend communities, in the new order.
		"""
		return await (await self.req.make_async_request("POST", f"/g/s-x{self.comId}/community/kindred/reorder", {"ndcIdList": comIds})).json()

	async def get_review_requests(self, start: int = 0, size: int = 25) -> list[dict[str, Any]]:
		"""
		The requests of the community to be listed again (``status``, ``responseMessage``).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/community/review-request?start={start}&size={size}")).json()).get("communityReviewRequestList") or []

	async def request_review(self) -> dict[str, Any]:
		"""
		Ask the team of AltAmino to list the community again.

		Not tested live: it sends a real request to the team of AltAmino.
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/community/review-request", {"timestamp": int(time() * 1000)})).json()

	async def get_listing_alert(self) -> str:
		"""
		The text that explains when a community is listed.

		Not tested live: new route of the server, checked against its source.
		"""
		return ((await (await self.req.make_async_request("GET", f"/x{self.comId}/s/community/official-listing-alert")).json()).get("officialListingAlert") or {}).get("content") or ""

	async def check_push(self) -> bool:
		"""
		Whether the account can send push notices to the members of the community.

		Not tested live: new route of the server, checked against its source.
		"""
		try:
			await self.req.make_async_request("GET", f"/x{self.comId}/s/push/check")
		except (exceptions.ActionNotAllowed, exceptions.InvalidRequest):
			return False
		return True

	async def get_push_tasks(self, status: list[int] | None = None, start: int = 0, size: int = 25) -> dict[str, Any]:
		"""
		The push notices of the community: ``pushTaskList`` and ``pushTaskCount``.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- status : Only these states (1 scheduled, 5 canceled...).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/push?start={start}&size={size}"
		if status: url += "&status=" + ",".join(str(x) for x in status)
		return await (await self.req.make_async_request("GET", url)).json()

	async def get_push_task(self, taskId: str) -> dict[str, Any]:
		"""
		One push notice of the community.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- taskId : ID of the notice.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/push/{taskId}")).json()).get("pushTask") or {}

	async def send_push(self, text: str, link: str | None = None, scheduledTime: int = 0) -> dict[str, Any]:
		"""
		Send a push notice to the phones of the members (24 a day per community).

		Not tested live: it reaches the phones of real members.

		**Parameters**
		- text : The notice, 1 to 200 characters.
		- link : What it opens, inside the community; the community if not given.
		- scheduledTime : When to send it (Unix time, within 7 days); now if 0.
		"""
		payload: dict[str, Any] = {"aps": {"alert": text}}
		if link: payload["u"] = link
		data = {"payload": payload, "scheduledTime": scheduledTime}
		return (await (await self.req.make_async_request("POST", f"/x{self.comId}/s/push", data)).json()).get("pushTask") or {}

	async def cancel_push(self, taskId: str) -> dict[str, Any]:
		"""
		Cancel a push notice that was not sent yet.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- taskId : ID of the notice.
		"""
		return (await (await self.req.make_async_request("POST", f"/x{self.comId}/s/push/{taskId}/status", {"status": 5})).json()).get("pushTask") or {}
