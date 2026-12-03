from __future__ import annotations
from zarpa.api.base import AsyncBaseClass
from zarpa.objects.resp import Community, BaseObject

from urllib.parse import quote

class GlobalCommunitiesModule(AsyncBaseClass):

	async def get_joined_communities(self, start: int = 0, size: int = 25) -> list[Community]:
		"""
		List of Communities the account is in.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = await (await self.req.make_async_request("GET", f"/g/s/community/joined?v=1&start={start}&size={size}")).json()
		return [Community({"community": x}) for x in result.get("communityList", [])]


	async def get_community_info(self, comId: int) -> Community:
		"""
		Information of an Community.

		**Parameters**
		- comId : ID of the Community.
		"""
		return Community(await(await self.req.make_async_request("GET", f"/g/s-x{comId}/community/info?withInfluencerList=1&withTopicList=true&influencerListOrderStrategy=fansCount")).json())



	async def join_community(self, comId: int, invitationId: str | None = None) -> BaseObject:
		"""
		Join a Community.

		**Parameters**
		- comId : ID of the Community.
		- invitationId : ID of the Invitation Code.
		"""
		
		data = {"uid": self.userId}
		if invitationId:data["invitationId"] = invitationId
		return BaseObject(await (await self.req.make_async_request("POST", f"/x{comId}/s/community/join", data)).json())

	async def request_join_community(self, comId: int, message: str = "") -> BaseObject:
		"""
		Request to join a Community.

		**Parameters**
		- comId : ID of the Community.
		- message : Message to be sent.
		"""
		return BaseObject(await (await self.req.make_async_request("POST", f"/x{comId}/s/community/membership-request", {"message": message, "uid": self.userId})).json())

	async def leave_community(self, comId: int) -> BaseObject:
		"""
		Leave a Community.

		**Parameters**
		- comId : ID of the Community.
		"""
		return BaseObject(await (await self.req.make_async_request("POST", f"/x{comId}/s/community/leave")).json())

	async def resolve_link(self, link: str) -> dict:
		"""
		What an AltAmino link points to (tested live with https://altamino.top/p/... links):
		``path`` like "x302/blog/ID" and ``extensions.linkInfo`` with ``objectId``,
		``objectType`` and ``ndcId``.

		**Parameters**
		- link : The link.
		"""
		data = await (await self.req.make_async_request("GET", f"/g/s/link-resolution?q={quote(link, safe='')}")).json()
		return data.get("linkInfoV2") or {}

	async def search_communities(self, query: str, language: str = "es", start: int = 0, size: int = 25) -> list[Community]:
		"""
		Search communities by name (tested live).

		**Parameters**
		- query : What to look for.
		- language : Language of the communities ("es", "en"...).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/community/search?q={quote(query, safe='')}&language={language}&start={start}&size={size}"
		return [Community(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("communityList") or []]

	async def get_suggested_communities(self, language: str = "es", start: int = 0, size: int = 25) -> list[Community]:
		"""
		The communities AltAmino suggests (tested live).

		**Parameters**
		- language : Language of the communities ("es", "en"...).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/community/suggested?language={language}&start={start}&size={size}"
		return [Community(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("communityList") or []]

	async def get_trending_communities(self, start: int = 0, size: int = 25) -> list[Community]:
		"""
		The trending communities (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [Community(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/community/trending?start={start}&size={size}")).json()).get("communityList") or []]

	async def get_trending_blogs(self, start: int = 0, size: int = 25) -> list[dict]:
		"""
		The trending posts of all AltAmino (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/g/s/blog?type=trending&start={start}&size={size}")).json()).get("blogList") or []

	async def get_announcements(self, language: str = "es", start: int = 0, size: int = 25) -> list[dict]:
		"""
		The announcements of AltAmino itself (news of the app) (tested live).

		**Parameters**
		- language : Language of the announcements ("es", "en"...).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/announcement?language={language}&start={start}&size={size}"
		return (await (await self.req.make_async_request("GET", url)).json()).get("blogList") or []

	async def get_reminders(self, comIds: list[int | str]) -> dict:
		"""
		What is pending in each community, by its ID: ``unreadChatThreadsCount``,
		``notificationsCount``, ``noticesCount``, ``hasCheckInToday`` and
		``consecutiveCheckInDays`` (tested live).

		**Parameters**
		- comIds : IDs of the communities.
		"""
		url = f"/g/s/reminder/check?ndcIds={','.join(str(c) for c in comIds)}"
		return (await (await self.req.make_async_request("GET", url)).json()).get("reminderCheckResultInCommunities") or {}

	async def get_store_items(self, section: str = "avatar-frame", start: int = 0, size: int = 25) -> list[dict]:
		"""
		What the AltAmino store sells (tested live).

		**Parameters**
		- section : "avatar-frame" or "chat-bubble".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/store/items?sectionGroupId={section}&start={start}&size={size}"
		return (await (await self.req.make_async_request("GET", url)).json()).get("storeItemList") or []
