from __future__ import annotations
from typing import Any
from time import time
from uuid import uuid4
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import resp
from zarpa.objects.resp import Blog, BaseObject, Comment, Community

from urllib.parse import quote

from zarpa.utils.pagination import Page

class GlobalCommunitiesModule(AsyncBaseClass):

	async def get_joined_communities(self, start: int = 0, size: int = 25) -> list[Community]:
		"""
		List of Communities the account is in (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = await (await self.req.make_async_request("GET", f"/g/s/community/joined?v=1&start={start}&size={size}")).json()
		return [Community({"community": x}) for x in result.get("communityList", [])]


	async def check_in_all(self, timezone: int = 0) -> dict[str, Any]:
		"""
		Daily check-in in every community of the account at once, like the button of the AltAmino
		app. Answers how it went: ``checkInCount``, ``alreadyCheckedInCount``, ``failedCount``,
		``totalCommunities`` and ``earnedCoins`` (tested live).

		**Parameters**
		- timezone : Difference with UTC in minutes (for example -300 for UTC-5).
		"""
		return await (await self.req.make_async_request("POST", "/g/s/check-in/all", {"timezone": timezone, "timestamp": int(time() * 1000)})).json()


	async def get_community_info(self, comId: int) -> Community:
		"""
		Information of an Community (tested live).

		**Parameters**
		- comId : ID of the Community.
		"""
		return Community(await(await self.req.make_async_request("GET", f"/g/s-x{comId}/community/info?withInfluencerList=1&withTopicList=true&influencerListOrderStrategy=fansCount")).json())



	async def join_community(self, comId: int, invitationId: str | None = None) -> BaseObject:
		"""
		Join a Community.

		Not tested live: it changes the communities of the account.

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

		Not tested live: it changes the communities of the account.

		**Parameters**
		- comId : ID of the Community.
		- message : Message to be sent.
		"""
		return BaseObject(await (await self.req.make_async_request("POST", f"/x{comId}/s/community/membership-request", {"message": message, "uid": self.userId})).json())

	async def leave_community(self, comId: int) -> BaseObject:
		"""
		Leave a Community.

		Not tested live: leaving a community loses its level and reputation.

		**Parameters**
		- comId : ID of the Community.
		"""
		return BaseObject(await (await self.req.make_async_request("POST", f"/x{comId}/s/community/leave")).json())

	async def resolve_link(self, link: str) -> dict[str, Any]:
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

	async def get_selected_communities(self, start: int = 0, size: int = 15) -> list[Community]:
		"""
		The communities the team of AltAmino picked for the discover screen of the app (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/topic/0/feed/topic?moduleId=selected&start={start}&size={size}"
		return [Community(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("communityList") or []]

	async def search_communities_by_amino_id(self, aminoId: str, start: int = 0, size: int = 25) -> list[Community]:
		"""
		Search communities by their Amino ID (the one of their link, ``altamino.top/c/<aminoId>``);
		a whole link works too (tested live).

		**Parameters**
		- aminoId : The Amino ID, or part of it.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/search/amino-id-and-link?q={quote(aminoId, safe='')}&start={start}&size={size}"
		result = (await (await self.req.make_async_request("GET", url)).json()).get("resultList") or []
		return [Community(x.get("refObject") or {}) for x in result]

	async def get_supported_languages(self) -> list[str]:
		"""The languages a community can have ("es", "en"...) (tested live)."""
		return (await (await self.req.make_async_request("GET", "/g/s/community-collection/supported-languages")).json()).get("supportedLanguages") or []

	async def get_announcement(self, blogId: str) -> Blog:
		"""
		One announcement of AltAmino itself (see ``get_announcements``) (tested live).

		**Parameters**
		- blogId : ID of the announcement.
		"""
		return Blog((await (await self.req.make_async_request("GET", f"/g/s/announcement/{blogId}")).json()).get("blog") or {})

	async def get_trending_blogs(self, start: int = 0, size: int = 25) -> list[Blog]:
		"""
		The trending posts of all AltAmino (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [Blog(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/blog?type=trending&start={start}&size={size}")).json()).get("blogList") or []]

	async def get_announcements(self, language: str = "es", start: int = 0, size: int = 25) -> list[Blog]:
		"""
		The announcements of AltAmino itself (news of the app) (tested live).

		**Parameters**
		- language : Language of the announcements ("es", "en"...).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/announcement?language={language}&start={start}&size={size}"
		return [Blog(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("blogList") or []]

	async def get_reminders(self, comIds: list[int | str]) -> dict[str, Any]:
		"""
		What is pending in each community, by its ID: ``unreadChatThreadsCount``,
		``notificationsCount``, ``noticesCount``, ``hasCheckInToday`` and
		``consecutiveCheckInDays`` (tested live).

		**Parameters**
		- comIds : IDs of the communities.
		"""
		url = f"/g/s/reminder/check?ndcIds={','.join(str(c) for c in comIds)}"
		return (await (await self.req.make_async_request("GET", url)).json()).get("reminderCheckResultInCommunities") or {}

	async def get_store_items(self, section: str = "avatar-frame", start: int = 0, size: int = 25) -> list[resp.StoreItem]:
		"""
		What the AltAmino store sells (tested live).

		**Parameters**
		- section : "avatar-frame" or "chat-bubble".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/store/items?sectionGroupId={section}&start={start}&size={size}"
		return [resp.StoreItem(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("storeItemList") or []]

	async def get_global_notifications_page(self, size: int = 25, pageToken: str | None = None) -> Page[dict[str, Any]]:
		"""
		The notifications of the global profile, with the token of the next page (tested live).

		**Parameters**
		- size : Size of the page.
		- pageToken : The ``next_page_token`` of the previous page.
		"""
		url = f"/g/s/notification?pagingType=t&size={size}"
		if pageToken: url += f"&pageToken={quote(pageToken, safe='')}"
		data = await (await self.req.make_async_request("GET", url)).json()
		return Page(list(data.get("notificationList") or []), (data.get("paging") or {}).get("nextPageToken"))

	async def get_live_layers(self) -> list[resp.LiveLayer]:
		"""
		How many people are doing each thing in all AltAmino right now (chatting, reading
		posts, in quizzes, polls, live chats...): one entry per ``topic`` (tested live).
		"""
		return [resp.LiveLayer(x) for x in (await (await self.req.make_async_request("GET", "/g/s/live-layer/homepage?v=2")).json()).get("liveLayerList") or []]

	async def get_global_blogs(self, size: int = 25) -> list[Blog]:
		"""
		The latest posts of the global space of AltAmino (community 0) (tested live).

		**Parameters**
		- size : Size of the list.
		"""
		return [Blog(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/feed/blog-all?pagingType=t&size={size}")).json()).get("blogList") or []]

	async def get_global_community_info(self) -> Community:
		"""
		The information of the global space of AltAmino (community 0) (tested live).
		"""
		return Community((await (await self.req.make_async_request("GET", "/g/s/community/info")).json()).get("community") or {})

	async def get_global_configuration(self) -> dict[str, Any]:
		"""
		The configuration of the global space of AltAmino (community 0) (tested live).
		"""
		return (await (await self.req.make_async_request("GET", "/g/s/community/configuration")).json()).get("configuration") or {}

	async def get_membership(self) -> dict[str, Any]:
		"""
		Whether the account has the paid membership: ``accountMembershipEnabled``,
		``premiumFeatureEnabled`` and ``membership`` (tested live).
		"""
		data = await (await self.req.make_async_request("GET", "/g/s/membership?force=true")).json()
		return {k: v for k, v in data.items() if not k.startswith("api:")}

	async def get_store_sections(self, section: str = "avatar-frame") -> list[resp.StoreSection]:
		"""
		The sections of the AltAmino store (tested live).

		**Parameters**
		- section : "avatar-frame" or "chat-bubble".
		"""
		return [resp.StoreSection(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/store/sections?sectionGroupId={section}&start=0&size=25")).json()).get("storeSectionList") or []]

	async def get_store_stickers(self, start: int = 0, size: int = 25) -> list[resp.StickerCollection]:
		"""
		The sticker collections of the AltAmino store (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.StickerCollection(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/sticker-collection?type=store&start={start}&size={size}")).json()).get("stickerCollectionList") or []]

	async def get_global_chat_bubbles(self) -> list[resp.ChatBubble]:
		"""
		The chat bubbles of the global profile (tested live).
		"""
		return [resp.ChatBubble(x) for x in (await (await self.req.make_async_request("GET", "/g/s/chat/chat-bubble?type=all-my-bubbles")).json()).get("chatBubbleList") or []]

	async def get_global_avatar_frames(self, start: int = 0, size: int = 25) -> list[resp.AvatarFrame]:
		"""
		The avatar frames of the global profile (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.AvatarFrame(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/avatar-frame?start={start}&size={size}")).json()).get("avatarFrameList") or []]

	async def get_global_sticker_collections(self, start: int = 0, size: int = 25) -> list[resp.StickerCollection]:
		"""
		The sticker collections active in the global profile (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/sticker-collection?type=my-active-collection&start={start}&size={size}"
		return [resp.StickerCollection(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("stickerCollectionList") or []]

	async def get_global_chat_bubble_templates(self, start: int = 0, size: int = 25) -> list[resp.ChatBubbleTemplate]:
		"""
		The templates to make your own chat bubble, in the global profile (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.ChatBubbleTemplate(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/chat/chat-bubble/templates?start={start}&size={size}")).json()).get("templateList") or []]

	async def get_global_blog(self, blogId: str) -> Blog:
		"""
		A post of the global space of AltAmino by its ID (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		"""
		return Blog((await (await self.req.make_async_request("GET", f"/g/s/blog/{blogId}")).json()).get("blog") or {})

	async def like_global_blog(self, blogId: str) -> dict[str, Any]:
		"""
		Like a post of the global space (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		"""
		data = {"value": 4, "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/g/s/blog/{blogId}/g-vote", data)).json()

	async def unlike_global_blog(self, blogId: str) -> dict[str, Any]:
		"""
		Remove the like from a post of the global space (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s/blog/{blogId}/g-vote")).json()

	async def get_global_blog_likes(self, blogId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Who liked a post of the global space (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/blog/{blogId}/g-vote?start={start}&size={size}")).json()).get("userProfileList") or []]

	async def get_global_blog_comments(self, blogId: str, sorting: str = "newest", start: int = 0, size: int = 25) -> list[Comment]:
		"""
		The comments of a post of the global space (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- sorting : "newest", "oldest" or "vote".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/blog/{blogId}/g-comment?sort={sorting}&start={start}&size={size}"
		return [Comment(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("commentList") or []]

	async def comment_on_global_blog(self, blogId: str, message: str, replyTo: str | None = None) -> Comment:
		"""
		Comment on a post of the global space, or answer a comment (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- message : The comment.
		- replyTo : ID of another comment, to answer it.
		"""
		data = {"content": message, "mediaList": [], "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		if replyTo: data["respondTo"] = replyTo
		return Comment((await (await self.req.make_async_request("POST", f"/g/s/blog/{blogId}/g-comment", data)).json()).get("comment") or {})

	async def delete_global_blog_comment(self, blogId: str, commentId: str) -> dict[str, Any]:
		"""
		Delete a comment of a post of the global space (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s/blog/{blogId}/g-comment/{commentId}")).json()

	async def tip_global_blog(self, blogId: str, coins: int) -> dict[str, Any]:
		"""
		Give coins to a post of the global space; they leave the wallet of the account
		(tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- coins : How many coins.
		"""
		data = {"coins": coins, "tippingContext": {"transactionId": str(uuid4())}, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/g/s/blog/{blogId}/tipping", data)).json()

	async def identify_community(self, link: str) -> dict[str, Any]:
		"""
		The community of a link like https://.../c/<aminoId>, of its Amino ID or of an invitation
		link or code (https://.../invite/<code>): ``community``, ``isCurrentUserJoined``,
		``isMembershipRequestedByCurrentUser`` (a request to join waits for the staff) and
		``path``; with an invitation, also ``invitationId`` (for ``join_community(comId,
		invitationId)``) and ``invitation`` (tested live with community links).

		**Parameters**
		- link : The link, the Amino ID of the community or the invitation.
		"""
		data = await (await self.req.make_async_request("GET", f"/g/s/community/link-identify?q={quote(link, safe='')}")).json()
		claves = ("community", "isCurrentUserJoined", "isMembershipRequestedByCurrentUser", "path", "invitationId", "invitation")
		return {key: data.get(key) for key in claves}

	async def report_global(self, objectId: str, objectType: int, reason: int = 200, message: str = "") -> dict[str, Any]:
		"""
		Report something of the global space (a global post, a profile...) to the team of
		AltAmino.

		Not tested live: it sends a real report to the team of AltAmino.

		**Parameters**
		- objectId : ID of the thing.
		- objectType : 0 a profile, 1 a post, 3 a comment, 12 a chat.
		- reason : 0 bullying, 1 inappropriate content, 2 spam, 3 art theft, 4 off-topic,
		  5 trolling, 200 other.
		- message : What happened.
		"""
		data = {"objectId": objectId, "objectType": objectType, "flagType": reason, "message": message, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", "/g/s/g-flag", data)).json()

	async def delete_global_notification(self, notificationId: str) -> dict[str, Any]:
		"""
		Delete one global notification of the account (tested live).

		**Parameters**
		- notificationId : ID of the notification (``get_global_notifications_page``).
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s/notification/{notificationId}")).json()

	async def clear_global_notifications(self) -> dict[str, Any]:
		"""
		Delete every global notification of the account (tested live).
		"""
		return await (await self.req.make_async_request("DELETE", "/g/s/notification")).json()

	async def add_global_bookmark(self, blogId: str) -> dict[str, Any]:
		"""
		Save a global post in the global bookmarks of the account (tested live).

		**Parameters**
		- blogId : ID of the global post.
		"""
		data = {"objectId": blogId, "objectType": 1, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", "/g/s/bookmark", data)).json()

	async def remove_global_bookmark(self, blogId: str) -> dict[str, Any]:
		"""
		Remove a global post from the global bookmarks (tested live).

		**Parameters**
		- blogId : ID of the global post.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s/bookmark/{blogId}")).json()

	async def get_global_bookmarks(self, start: int = 0, size: int = 20) -> list[resp.Bookmark]:
		"""
		The global bookmarks of the account: ``refObjectId`` and the post in ``refObject`` (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Bookmark(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/bookmark?start={start}&size={size}")).json()).get("bookmarkList") or []]

	async def reorder_communities(self, comIds: list[int]) -> dict[str, Any]:
		"""
		Order the communities of the account, as in the side list of the app (tested live).

		**Parameters**
		- comIds : IDs of the communities, in the new order.
		"""
		data = {"ndcIdList": comIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", "/g/s/community/joined/reorder", data)).json()

	async def buy_global_store_item(self, objectId: str, objectType: int) -> resp.StoreItem:
		"""
		Buy something of the global store; it costs its price in coins (free ones too).

		Not tested live: it spends coins.

		**Parameters**
		- objectId : ID of the item (``refObjectId`` in ``get_store_items``).
		- objectType : 114 a sticker collection, 116 a chat bubble, 122 an avatar frame.
		"""
		data = {"objectId": objectId, "objectType": objectType, "timestamp": int(time() * 1000)}
		return resp.StoreItem((await (await self.req.make_async_request("POST", "/g/s/store/purchase", data)).json()).get("storeItem") or {})

	async def get_membership_products(self) -> list[dict[str, Any]]:
		"""
		What Amino+ costs, in coins (tested live; empty while AltAmino does not sell it for coins).
		"""
		return (await (await self.req.make_async_request("GET", "/g/s/membership/product/v2")).json()).get("productList") or []

	async def set_membership_auto_renew(self, autoRenew: bool) -> dict[str, Any]:
		"""
		Turn on or off the renewal of Amino+; only for accounts with Amino+.

		Not tested live: it needs AltAmino+.

		**Parameters**
		- autoRenew : True to renew it.
		"""
		data = {"paymentType": 1, "paymentContext": {"isAutoRenew": autoRenew}, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", "/g/s/membership/config", data)).json()

	async def get_global_sticker_collection(self, collectionId: str) -> resp.StickerCollection:
		"""
		A sticker collection of the global store or of an account, with its stickers (tested live).

		**Parameters**
		- collectionId : ID of the collection.
		"""
		return resp.StickerCollection((await (await self.req.make_async_request("GET", f"/g/s/sticker-collection/{collectionId}?includeStickers=true")).json()).get("stickerCollection") or {})


	#descubrir

	async def get_popular_communities(self, language: str | None = None, categoryId: int | None = None, start: int = 0, size: int = 25) -> list[Community]:
		"""
		The popular communities the account has not joined.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- language : Language of the communities ("es", "en"...); the account's if not given.
		- categoryId : Only the communities of a category.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return await self._discover("popular", language, categoryId, start, size)

	async def get_emerging_communities(self, language: str | None = None, categoryId: int | None = None, start: int = 0, size: int = 25) -> list[Community]:
		"""
		The new communities that are growing, the account has not joined.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- language : Language of the communities ("es", "en"...); the account's if not given.
		- categoryId : Only the communities of a category.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return await self._discover("emerging", language, categoryId, start, size)

	async def _discover(self, mode: str, language: str | None, categoryId: int | None, start: int, size: int) -> list[Community]:
		url = f"/g/s/community/{mode}?start={start}&size={size}"
		if language: url += f"&language={language}"
		if categoryId is not None: url += f"&categoryId={categoryId}"
		return [Community(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("communityList") or []]

	async def get_managed_communities(self, query: str = "", start: int = 0, size: int = 25) -> dict[str, Any]:
		"""
		The communities where the account is leader or agent: ``communityList``,
		``communityCount`` and ``userInfoInCommunities``.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- query : Only the communities whose name has this.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/community/managed?start={start}&size={size}"
		if query: url += f"&q={quote(query)}"
		return await (await self.req.make_async_request("GET", url)).json()

	async def get_highlights(self, start: int = 0, size: int = 20) -> dict[str, Any]:
		"""
		The highlights of AltAmino: the team's picks first, then the popular ones
		(``highlightList``, each with ``type`` blog, chat or community, and ``hasMore``).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return await (await self.req.make_async_request("GET", f"/g/s/highlights?start={start}&size={size}")).json()

	async def get_spotlight(self, moduleId: str = "", language: str | None = None, start: int = 0, size: int = 15) -> dict[str, Any]:
		"""
		The spotlight of the discover screen of the app.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- moduleId : The module of the screen.
		- language : Language; the account's if not given.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/topic/0/feed/spotlight?moduleId={quote(moduleId)}&start={start}&size={size}"
		if language: url += f"&language={language}"
		return await (await self.req.make_async_request("GET", url)).json()

	async def get_discover_chats(self, moduleId: str, language: str | None = None, start: int = 0, size: int = 20) -> dict[str, Any]:
		"""
		The public chats of a module of the discover screen of the app.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- moduleId : The module of the screen.
		- language : Language; the account's if not given.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/topic/0/feed/chat?moduleId={quote(moduleId)}&start={start}&size={size}"
		if language: url += f"&language={language}"
		return await (await self.req.make_async_request("GET", url)).json()

	async def get_global_stories(self, start: int = 0, size: int = 15) -> dict[str, Any]:
		"""
		The stories published to the global side, newest first (``itemList``, ``blogList``...).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return await (await self.req.make_async_request("GET", f"/g/s/topic/0/feed/story?start={start}&size={size}")).json()

	#anuncios y burbujas

	async def vote_announcement(self, announcementId: str, value: int = 4) -> dict[str, Any]:
		"""
		Like an announcement of AltAmino.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- announcementId : ID of the announcement.
		- value : The reaction, 4 a like (the same values as a post).
		"""
		return await (await self.req.make_async_request("POST", f"/g/s/announcement/{announcementId}/vote", {"value": value})).json()

	async def unvote_announcement(self, announcementId: str) -> dict[str, Any]:
		"""
		Remove the like of an announcement of AltAmino.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- announcementId : ID of the announcement.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s/announcement/{announcementId}/vote")).json()

	async def activate_chat_bubble(self, bubbleId: str) -> dict[str, Any]:
		"""
		Turn on one of the account's chat bubbles (it can then be used in chats).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- bubbleId : ID of the bubble.
		"""
		return await (await self.req.make_async_request("POST", f"/g/s/chat/chat-bubble/{bubbleId}/activate")).json()

	async def deactivate_chat_bubble(self, bubbleId: str) -> dict[str, Any]:
		"""
		Turn off one of the account's chat bubbles.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- bubbleId : ID of the bubble.
		"""
		return await (await self.req.make_async_request("POST", f"/g/s/chat/chat-bubble/{bubbleId}/deactivate")).json()

	async def generate_chat_bubble(self, templateId: str, content: bytes) -> resp.ChatBubble:
		"""
		Make a chat bubble of the account's own from a template.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- templateId : ID of the template (``get_global_chat_bubble_templates``).
		- content : The bubble as a zip: config.json and its images.
		"""
		data = await (await self.req.make_async_request("POST", f"/g/s/chat/chat-bubble/templates/{templateId}/generate", content, headers={"Content-Type": "application/octet-stream"})).json()
		return resp.ChatBubble(data.get("chatBubble") or {})
