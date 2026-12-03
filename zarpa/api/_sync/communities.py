#GENERADO por herramientas/sincrono.py desde zarpa/api/_async/communities.py: no lo edites a mano;
#cambia el asíncrono y vuelve a generar.
from __future__ import annotations
from zarpa.api.base import SyncBaseClass
from zarpa.objects.resp import Community, BaseObject

from urllib.parse import quote

from zarpa.utils.pagination import Page

class GlobalCommunitiesModule(SyncBaseClass):

	def get_joined_communities(self, start: int = 0, size: int = 25) -> list[Community]:
		"""
		List of Communities the account is in.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (self.req.make_request("GET", f"/g/s/community/joined?v=1&start={start}&size={size}")).json()
		return [Community({"community": x}) for x in result.get("communityList", [])]


	def get_community_info(self, comId: int) -> Community:
		"""
		Information of an Community.

		**Parameters**
		- comId : ID of the Community.
		"""
		return Community((self.req.make_request("GET", f"/g/s-x{comId}/community/info?withInfluencerList=1&withTopicList=true&influencerListOrderStrategy=fansCount")).json())



	def join_community(self, comId: int, invitationId: str | None = None) -> BaseObject:
		"""
		Join a Community.

		**Parameters**
		- comId : ID of the Community.
		- invitationId : ID of the Invitation Code.
		"""
		
		data = {"uid": self.userId}
		if invitationId:data["invitationId"] = invitationId
		return BaseObject((self.req.make_request("POST", f"/x{comId}/s/community/join", data)).json())

	def request_join_community(self, comId: int, message: str = "") -> BaseObject:
		"""
		Request to join a Community.

		**Parameters**
		- comId : ID of the Community.
		- message : Message to be sent.
		"""
		return BaseObject((self.req.make_request("POST", f"/x{comId}/s/community/membership-request", {"message": message, "uid": self.userId})).json())

	def leave_community(self, comId: int) -> BaseObject:
		"""
		Leave a Community.

		**Parameters**
		- comId : ID of the Community.
		"""
		return BaseObject((self.req.make_request("POST", f"/x{comId}/s/community/leave")).json())

	def resolve_link(self, link: str) -> dict:
		"""
		What an AltAmino link points to (tested live with https://altamino.top/p/... links):
		``path`` like "x302/blog/ID" and ``extensions.linkInfo`` with ``objectId``,
		``objectType`` and ``ndcId``.

		**Parameters**
		- link : The link.
		"""
		data = (self.req.make_request("GET", f"/g/s/link-resolution?q={quote(link, safe='')}")).json()
		return data.get("linkInfoV2") or {}

	def search_communities(self, query: str, language: str = "es", start: int = 0, size: int = 25) -> list[Community]:
		"""
		Search communities by name (tested live).

		**Parameters**
		- query : What to look for.
		- language : Language of the communities ("es", "en"...).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/community/search?q={quote(query, safe='')}&language={language}&start={start}&size={size}"
		return [Community(x) for x in ((self.req.make_request("GET", url)).json()).get("communityList") or []]

	def get_suggested_communities(self, language: str = "es", start: int = 0, size: int = 25) -> list[Community]:
		"""
		The communities AltAmino suggests (tested live).

		**Parameters**
		- language : Language of the communities ("es", "en"...).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/community/suggested?language={language}&start={start}&size={size}"
		return [Community(x) for x in ((self.req.make_request("GET", url)).json()).get("communityList") or []]

	def get_trending_communities(self, start: int = 0, size: int = 25) -> list[Community]:
		"""
		The trending communities (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [Community(x) for x in ((self.req.make_request("GET", f"/g/s/community/trending?start={start}&size={size}")).json()).get("communityList") or []]

	def get_trending_blogs(self, start: int = 0, size: int = 25) -> list[dict]:
		"""
		The trending posts of all AltAmino (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return ((self.req.make_request("GET", f"/g/s/blog?type=trending&start={start}&size={size}")).json()).get("blogList") or []

	def get_announcements(self, language: str = "es", start: int = 0, size: int = 25) -> list[dict]:
		"""
		The announcements of AltAmino itself (news of the app) (tested live).

		**Parameters**
		- language : Language of the announcements ("es", "en"...).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/announcement?language={language}&start={start}&size={size}"
		return ((self.req.make_request("GET", url)).json()).get("blogList") or []

	def get_reminders(self, comIds: list[int | str]) -> dict:
		"""
		What is pending in each community, by its ID: ``unreadChatThreadsCount``,
		``notificationsCount``, ``noticesCount``, ``hasCheckInToday`` and
		``consecutiveCheckInDays`` (tested live).

		**Parameters**
		- comIds : IDs of the communities.
		"""
		url = f"/g/s/reminder/check?ndcIds={','.join(str(c) for c in comIds)}"
		return ((self.req.make_request("GET", url)).json()).get("reminderCheckResultInCommunities") or {}

	def get_store_items(self, section: str = "avatar-frame", start: int = 0, size: int = 25) -> list[dict]:
		"""
		What the AltAmino store sells (tested live).

		**Parameters**
		- section : "avatar-frame" or "chat-bubble".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/store/items?sectionGroupId={section}&start={start}&size={size}"
		return ((self.req.make_request("GET", url)).json()).get("storeItemList") or []

	def get_global_notifications_page(self, size: int = 25, pageToken: str | None = None) -> Page[dict]:
		"""
		The notifications of the global profile, with the token of the next page (tested live).

		**Parameters**
		- size : Size of the page.
		- pageToken : The ``next_page_token`` of the previous page.
		"""
		url = f"/g/s/notification?pagingType=t&size={size}"
		if pageToken: url += f"&pageToken={quote(pageToken, safe='')}"
		data = (self.req.make_request("GET", url)).json()
		return Page(list(data.get("notificationList") or []), (data.get("paging") or {}).get("nextPageToken"))

	def get_live_layers(self) -> list[dict]:
		"""
		How many people are doing each thing in all AltAmino right now (chatting, reading
		posts, in quizzes, polls, live chats...): one entry per ``topic`` (tested live).
		"""
		return ((self.req.make_request("GET", "/g/s/live-layer/homepage?v=2")).json()).get("liveLayerList") or []

	def get_global_blogs(self, size: int = 25) -> list[dict]:
		"""
		The latest posts of the global space of AltAmino (community 0) (tested live).

		**Parameters**
		- size : Size of the list.
		"""
		return ((self.req.make_request("GET", f"/g/s/feed/blog-all?pagingType=t&size={size}")).json()).get("blogList") or []

	def get_global_community_info(self) -> dict:
		"""
		The information of the global space of AltAmino (community 0) (tested live).
		"""
		return ((self.req.make_request("GET", "/g/s/community/info")).json()).get("community") or {}

	def get_global_configuration(self) -> dict:
		"""
		The configuration of the global space of AltAmino (community 0) (tested live).
		"""
		return ((self.req.make_request("GET", "/g/s/community/configuration")).json()).get("configuration") or {}

	def get_membership(self) -> dict:
		"""
		Whether the account has the paid membership: ``accountMembershipEnabled``,
		``premiumFeatureEnabled`` and ``membership`` (tested live).
		"""
		data = (self.req.make_request("GET", "/g/s/membership?force=true")).json()
		return {k: v for k, v in data.items() if not k.startswith("api:")}

	def get_store_sections(self, section: str = "avatar-frame") -> list[dict]:
		"""
		The sections of the AltAmino store (tested live).

		**Parameters**
		- section : "avatar-frame" or "chat-bubble".
		"""
		return ((self.req.make_request("GET", f"/g/s/store/sections?sectionGroupId={section}&start=0&size=25")).json()).get("storeSectionList") or []

	def get_store_stickers(self, start: int = 0, size: int = 25) -> list[dict]:
		"""
		The sticker collections of the AltAmino store (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return ((self.req.make_request("GET", f"/g/s/sticker-collection?type=store&start={start}&size={size}")).json()).get("stickerCollectionList") or []

	def get_global_chat_bubbles(self) -> list[dict]:
		"""
		The chat bubbles of the global profile (tested live).
		"""
		return ((self.req.make_request("GET", "/g/s/chat/chat-bubble?type=all-my-bubbles")).json()).get("chatBubbleList") or []

	def get_global_avatar_frames(self, start: int = 0, size: int = 25) -> list[dict]:
		"""
		The avatar frames of the global profile (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return ((self.req.make_request("GET", f"/g/s/avatar-frame?start={start}&size={size}")).json()).get("avatarFrameList") or []

	def get_global_sticker_collections(self, start: int = 0, size: int = 25) -> list[dict]:
		"""
		The sticker collections active in the global profile (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/sticker-collection?type=my-active-collection&start={start}&size={size}"
		return ((self.req.make_request("GET", url)).json()).get("stickerCollectionList") or []

	def get_global_chat_bubble_templates(self, start: int = 0, size: int = 25) -> list[dict]:
		"""
		The templates to make your own chat bubble, in the global profile (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return ((self.req.make_request("GET", f"/g/s/chat/chat-bubble/templates?start={start}&size={size}")).json()).get("templateList") or []
