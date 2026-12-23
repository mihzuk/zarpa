from __future__ import annotations
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import args, resp
from zarpa import exceptions

from time import time
from uuid import uuid4
from typing import Any, IO

from zarpa.utils.media import read_media
from zarpa.utils.pagination import Page
from urllib.parse import quote

_LIVE_LAYER_KINDS = (
	"pages",
	"blogs",
	"quizzes",
	"polls",
	"commenting-blogs",
	"voting-blogs",
	"public-chats",
	"public-live-chats",
	"public-vv-chats",
	"public-watching-videos",
)


class CommunityModule(AsyncBaseClass):
	comId: str | int | None

	async def upload_media(self, file: bytes | IO[Any], fileType: str | None = None) -> resp.MediaObject:
		"""
		Upload an image or an audio to the AltAmino servers. The link is in ``mediaValue``
		(for example, for ``post_blog(images=[...])``) (tested live).

		**Parameters**
		- file : The bytes, or a file opened in binary mode.
		- fileType : image/jpeg, image/png, image/gif, audio/aac. Required with bytes.
		"""
		content, fileType = read_media(file, fileType)
		return resp.MediaObject(await (await self.req.make_async_request("POST", "/g/s/media/upload", content, headers={"Content-Type": fileType})).json())

	async def check_in(self, timezone: int = 0, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Daily check-in in the community, like the button in the app (tested live).

		**Parameters**
		- timezone : Difference with UTC in minutes (for example -300 for UTC-5).
		"""
		data = {"timezone": timezone, "timestamp": int(time() * 1000)}
		comId = comId or self.comId
		#en el ámbito global (client.get_global_client()) es la recompensa diaria de la cartera
		route = "/g/s/wallet/daily-reward" if str(comId) == "0" else f"/x{comId}/s/check-in"
		return await (await self.req.make_async_request("POST", route, data)).json()

	async def play_lottery(self, timezone: int = 0, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Play the check-in lottery (once a day). The prize is in ``lotteryLog.awardValue`` (tested live).

		**Parameters**
		- timezone : Difference with UTC in minutes.
		"""
		data = {"timezone": timezone, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/check-in/lottery", data)).json()

	async def get_leaderboard(self, type: int = args.LeaderboardTypes.Day, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.UserProfile]:
		"""
		Community leaderboard (tested live).

		**Parameters**
		- type : ``args.LeaderboardTypes`` (Day, Week, Reputation, Check, Quiz).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		if type not in args.LeaderboardTypes.all: raise exceptions.WrongType(type)
		result = (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/leaderboard?rankingType={type}&start={start}&size={size}")).json())["userProfileList"]
		return [resp.UserProfile(x) for x in result]

	async def get_notices(self, status: int = 1, start: int = 0, size: int = 25, comId: str | int | None = None, type: str = "usersV2") -> list[resp.Notice]:
		"""
		Staff notices for the account (for example an invitation to become curator or leader) (tested live).

		**Parameters**
		- status : 1 for the pending ones.
		- start : Where to start the list.
		- size : Size of the list.
		- type : "usersV2" (notices for the account) or "management" (notices of the staff management).
		"""
		return [resp.Notice(x) for x in (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/notice?type={type}&status={status}&start={start}&size={size}")).json()).get("noticeList") or []]

	async def accept_notice(self, noticeId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Accept a notice, like the "Accept" button (for example a curator invitation).
		The server only accepts it with an empty form body (tested live).

		**Parameters**
		- noticeId : ID of the notice (from ``get_notices``).
		"""
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/notice/{noticeId}/accept", headers={"Content-Type": "application/x-www-form-urlencoded"})).json()

	async def get_notifications_page(self, size: int = 25, pageToken: str | None = None, comId: str | int | None = None) -> Page[dict[str, Any]]:
		"""
		The notifications of the account in the community (likes, comments, follows...), from
		newest to oldest, with the token of the next page (tested live).

		**Parameters**
		- size : Size of the page.
		- pageToken : The ``next_page_token`` of the previous page.
		"""
		url = f"/x{comId or self.comId}/s/notification?pagingType=t&size={size}"
		if pageToken: url += f"&pageToken={quote(pageToken, safe='')}"
		data = await (await self.req.make_async_request("GET", url)).json()
		return Page(list(data.get("notificationList") or []), (data.get("paging") or {}).get("nextPageToken"))

	async def mark_notifications_read(self, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Mark all the notifications of the account in the community as read (tested live).
		"""
		data = {"timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/notification/checked", data)).json()

	async def get_community_stats(self, comId: str | int | None = None) -> dict[str, Any]:
		"""
		The numbers of the community: totalMembers, dailyActiveMembers, monthlyActiveMembers,
		newMembersToday, totalPostsCreated, totalTimeSpent (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/stats")).json()).get("communityStats") or {}

	async def get_shared_files(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.SharedFile]:
		"""
		The latest files of the shared folder of the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.SharedFile(x) for x in (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/shared-folder/files?type=latest&start={start}&size={size}")).json()).get("fileList") or []]

	async def get_staff_stats(self, comId: str | int | None = None) -> list[resp.UserProfile]:
		"""
		The activity of the staff: each one with ``adminLogCountIn7Days`` and
		``avgDailySpendTimeIn7Days`` in its data (tested live). Only for the staff.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/stats/moderation")).json()
		return [resp.UserProfile(x) for x in data.get("userProfileList") or data.get("userList") or []]

	async def get_guidelines(self, comId: str | int | None = None) -> dict[str, Any]:
		"""
		The rules of the community, the ones in the app: ``content`` and ``mediaList`` (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/guideline")).json()).get("communityGuideline") or {}

	async def get_community_configuration(self, comId: str | int | None = None) -> dict[str, Any]:
		"""
		The configuration of the community: ``appearance``, ``general``, ``module`` and ``page``
		(tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/configuration")).json()).get("configuration") or {}

	async def get_block_list(self, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Who the account has blocked (``blockedUidList``) and who has blocked the account
		(``blockerUidList``), in the community (tested live).
		"""
		data = await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/block/full-list")).json()
		return {"blockedUidList": data.get("blockedUidList") or [], "blockerUidList": data.get("blockerUidList") or []}

	async def get_live_layers(self, comId: str | int | None = None) -> list[resp.LiveLayer]:
		"""
		How many people are doing each thing in the community right now: one entry per
		``topic`` (tested live).
		"""
		return [resp.LiveLayer(x) for x in (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/live-layer/homepage?v=2")).json()).get("liveLayerList") or []]

	async def get_live_layer_detail(self, kind: str, start: int = 0, size: int = 20, pageToken: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Detailed live-layer list for what people are doing right now.

		Not tested live: checked against the server source (``routers/live_detail.py``).

		**Parameters**
		- kind : ``"pages"``, ``"blogs"``, ``"quizzes"``, ``"polls"``, ``"commenting-blogs"``,
		  ``"voting-blogs"``, ``"public-chats"``, ``"public-live-chats"``, ``"public-vv-chats"``
		  or ``"public-watching-videos"``.
		- start : Where to start the list.
		- size : Size of the list.
		- pageToken : Token of the next page.
		- comId : Community ID (optional).
		"""
		if kind not in _LIVE_LAYER_KINDS:
			raise exceptions.WrongType(f"Unknown live-layer kind: {kind!r}")
		url = f"/x{comId or self.comId}/s/live-layer/{kind}?start={start}&size={size}"
		if pageToken: url += f"&pageToken={quote(pageToken, safe='')}"
		return await (await self.req.make_async_request("GET", url)).json()

	async def get_shared_folders(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.SharedFolder]:
		"""
		The folders of the shared folder of the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.SharedFolder(x) for x in (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/shared-folder/folders?start={start}&size={size}")).json()).get("folderList") or []]

	async def get_shared_folder_stats(self, comId: str | int | None = None) -> dict[str, Any]:
		"""
		How many files and folders the shared folder of the community has (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/shared-folder/stats")).json()).get("stats") or {}

	async def get_chat_bubble_templates(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.ChatBubbleTemplate]:
		"""
		The templates to make your own chat bubble in the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.ChatBubbleTemplate(x) for x in (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/chat/chat-bubble/templates?start={start}&size={size}")).json()).get("templateList") or []]

	async def get_chat_bubble(self, bubbleId: str, comId: str | int | None = None) -> resp.ChatBubble:
		"""
		The details of a chat bubble (tested live).

		**Parameters**
		- bubbleId : ID of the bubble.
		"""
		return resp.ChatBubble((await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/chat/chat-bubble/{bubbleId}")).json()).get("chatBubble") or {})

	async def get_avatar_frame(self, frameId: str, comId: str | int | None = None) -> resp.AvatarFrame:
		"""
		The details of an avatar frame (tested live).

		**Parameters**
		- frameId : ID of the frame.
		"""
		return resp.AvatarFrame((await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/avatar-frame/{frameId}")).json()).get("avatarFrame") or {})

	async def get_community_stickers(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.StickerCollection]:
		"""
		The sticker collections shared by the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{comId or self.comId}/s/sticker-collection?type=community-shared&start={start}&size={size}"
		return [resp.StickerCollection(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("stickerCollectionList") or []]

	async def get_community_store_items(self, section: str = "avatar-frame", start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.StoreItem]:
		"""
		What the store sells inside the community (tested live).

		**Parameters**
		- section : "avatar-frame" or "chat-bubble".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{comId or self.comId}/s/store/items?sectionGroupId={section}&start={start}&size={size}"
		return [resp.StoreItem(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("storeItemList") or []]

	async def get_community_store_sections(self, comId: str | int | None = None) -> list[resp.StoreSection]:
		"""
		The sections of the store inside the community (tested live).
		"""
		return [resp.StoreSection(x) for x in (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/store/sections")).json()).get("storeSectionList") or []]

	async def get_avatar_frames(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.AvatarFrame]:
		"""
		The avatar frames the account has (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.AvatarFrame(x) for x in (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/avatar-frame?start={start}&size={size}")).json()).get("avatarFrameList") or []]

	async def apply_avatar_frame(self, frameId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Put on one of the account's avatar frames in the community; the profile shows it in
		``iconFrameId`` (tested live). The frames are in ``get_avatar_frames``.

		**Parameters**
		- frameId : ID of the frame.
		"""
		data = {"frameId": frameId, "applyToAll": 0, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/avatar-frame/apply", data)).json()

	async def get_chat_bubbles(self, comId: str | int | None = None) -> list[resp.ChatBubble]:
		"""
		The chat bubbles the account has; the one in use is ``currentSelectedBubbleId`` (tested live).
		"""
		return [resp.ChatBubble(x) for x in (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/chat/chat-bubble?type=all-my-bubbles")).json()).get("chatBubbleList") or []]

	async def get_sticker_collections(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.StickerCollection]:
		"""
		The sticker collections the account has active (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.StickerCollection(x) for x in (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/sticker-collection?includeStickers=false&type=my-active-collection&start={start}&size={size}")).json()).get("stickerCollectionList") or []]

	async def get_share_link(self, objectId: str, objectType: int = 1) -> str:
		"""
		The link to share something of the community, as the "share" button of the app
		(tested live).

		**Parameters**
		- objectId : ID of the thing.
		- objectType : 0 a profile, 1 a post, 2 a wiki entry, 12 a chat.
		"""
		data = {"objectId": objectId, "objectType": objectType, "targetCode": 1, "timestamp": int(time() * 1000)}
		info = (await (await self.req.make_async_request("POST", f"/x{self.comId}/s/link-resolution", data)).json()).get("linkInfoV2") or {}
		return ((info.get("extensions") or {}).get("linkInfo") or {}).get("shareURLShortCode") or ""

	async def report(self, objectId: str, objectType: int, reason: int = 200, message: str = "", parentId: str | None = None, parentType: int | None = None) -> dict[str, Any]:
		"""
		Report something to the staff of the community, like the "report" button of the app.
		A second report of the same thing changes the first one (tested live).

		**Parameters**
		- objectId : ID of the thing.
		- objectType : 0 a profile, 1 a post, 2 a wiki entry, 3 a comment, 7 a message, 12 a chat,
		  109 a shared file.
		- reason : 0 bullying, 1 inappropriate content, 2 spam, 3 art theft, 4 off-topic,
		  5 trolling, 200 other.
		- message : What happened.
		- parentId : For a message, the ID of its chat; for a comment, the ID of where it is.
		- parentType : The type of the parent, with the codes of objectType.
		"""
		data: dict[str, Any] = {"objectId": objectId, "objectType": objectType, "flagType": reason, "message": message, "timestamp": int(time() * 1000)}
		if parentId: data["parentId"] = parentId
		if parentType is not None: data["parentType"] = parentType
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/flag", data)).json()

	async def get_official_guidelines(self, language: str = "es") -> dict[str, Any]:
		"""
		The rules of AltAmino for every community: ``content`` and ``mediaList`` (tested live).

		**Parameters**
		- language : Language of the text ("es", "en"...).
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/community/official-guideline?language={language}")).json()
		return data.get("officialGuideline") or {}

	async def get_my_status(self) -> dict[str, Any]:
		"""
		How the account is in the community: ``hasCheckInToday``, ``consecutiveCheckInDays``,
		``canPlayLottery``, ``userProfile`` and, for the staff, the pending work in
		``communityGeneralCheckResult`` (tested live).
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/community/general-check")).json()
		return {key: value for key, value in data.items() if not key.startswith("api:")}

	async def get_check_in_stats(self, userId: str | None = None, timezone: int = 0) -> dict[str, Any]:
		"""
		The check-in streak of a member: ``consecutiveCheckInDays`` and ``brokenStreaks`` (tested live).

		**Parameters**
		- userId : ID of the User; by default, the account.
		- timezone : Minutes from UTC of the day to count.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/check-in/stats/{userId or self.userId}?timezone={timezone}")).json()
		return {key: data.get(key) for key in ("consecutiveCheckInDays", "brokenStreaks")}

	async def get_check_in_history(self, startTime: int, stopTime: int | None = None, timezone: int = 0) -> dict[str, Any]:
		"""
		The check-ins of the account between two moments: ``consecutiveCheckInDays``,
		``hasCheckInToday``, ``history`` (one bit per day, in base64) and what a repair costs
		(``streakRepairCoinCost``) (tested live).

		**Parameters**
		- startTime : Start, in seconds since 1970.
		- stopTime : End, in seconds since 1970; by default, now.
		- timezone : Minutes from UTC of the days.
		"""
		url = f"/x{self.comId}/s/check-in/history?startTime={startTime}&timezone={timezone}"
		if stopTime: url += f"&stopTime={stopTime}"
		data = await (await self.req.make_async_request("GET", url)).json()
		return data.get("checkInHistory") or {}

	async def repair_check_in(self, method: int = 1) -> dict[str, Any]:
		"""
		Fill the last day without check-in, to keep the streak. It costs coins (30, see
		``get_check_in_history``) or, with Amino+, is free once a month.

		Not tested live: it spends coins.

		**Parameters**
		- method : 1 to pay with coins, 2 with Amino+.
		"""
		data = {"repairMethod": method, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/check-in/repair", data)).json()

	async def delete_notification(self, notificationId: str) -> dict[str, Any]:
		"""
		Delete one notification of the account in the community (tested live).

		**Parameters**
		- notificationId : ID of the notification (``get_notifications_page``).
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/notification/{notificationId}")).json()

	async def clear_notifications(self) -> dict[str, Any]:
		"""
		Delete every notification of the account in the community (tested live).
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/notification")).json()

	async def get_quick_access(self, start: int = 0, size: int = 20) -> list[resp.UserProfile]:
		"""
		The members the account keeps in quick access (its favourite members) (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-group/quick-access?start={start}&size={size}")).json()
		return [resp.UserProfile(x) for x in data.get("userProfileList") or []]

	async def add_to_quick_access(self, userId: str) -> dict[str, Any]:
		"""
		Put a member in the quick access of the account (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-group/quick-access/{userId}", {"timestamp": int(time() * 1000)})).json()

	async def remove_from_quick_access(self, userId: str) -> dict[str, Any]:
		"""
		Take a member out of the quick access of the account (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/user-group/quick-access/{userId}")).json()

	async def reorder_quick_access(self, userIds: list[str]) -> dict[str, Any]:
		"""
		Order the quick access of the account: the members of the list go first, in that order (tested live).

		**Parameters**
		- userIds : IDs of the members.
		"""
		data = {"uidList": userIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-group/quick-access/position", data)).json()

	async def get_shared_file(self, fileId: str) -> resp.SharedFile:
		"""
		One file of the shared folder: ``title``, ``media``, ``author``, likes and comments (tested live).

		**Parameters**
		- fileId : ID of the file.
		"""
		return resp.SharedFile((await (await self.req.make_async_request("GET", f"/x{self.comId}/s/shared-folder/files/{fileId}")).json()).get("file") or {})

	async def get_user_shared_files(self, userId: str | None = None, start: int = 0, size: int = 25) -> list[resp.SharedFile]:
		"""
		The files someone uploaded to the shared folder; by default, the account (tested live).

		**Parameters**
		- userId : ID of the User.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/shared-folder/files?type=my-uploads&start={start}&size={size}" if not userId else f"/x{self.comId}/s/shared-folder/files?uid={userId}&start={start}&size={size}"
		return [resp.SharedFile(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("fileList") or []]

	async def upload_shared_files(self, images: list[str], title: str = "", folderId: str | None = None) -> list[resp.SharedFile]:
		"""
		Put images in the shared folder (up to 50, links of ``upload_media``), and in one of its
		folders if you want (tested live). Returns the new files.

		**Parameters**
		- images : Links of the images.
		- title : Title of the files.
		- folderId : ID of a folder to put them in.
		"""
		data: dict[str, Any] = {"mediaList": [[100, link, None] for link in images], "title": title, "timestamp": int(time() * 1000)}
		if folderId: data["folderId"] = folderId
		return [resp.SharedFile(x) for x in (await (await self.req.make_async_request("POST", f"/x{self.comId}/s/shared-folder/files", data)).json()).get("fileList") or []]

	async def rename_shared_file(self, fileId: str, title: str) -> resp.SharedFile:
		"""
		Change the title of a file of the shared folder; its author or the staff (tested live).

		**Parameters**
		- fileId : ID of the file.
		- title : The new title.
		"""
		data = {"title": title, "timestamp": int(time() * 1000)}
		return resp.SharedFile((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/shared-folder/files/{fileId}/title", data)).json()).get("file") or {})

	async def delete_shared_files(self, fileIds: list[str]) -> dict[str, Any]:
		"""
		Delete files of the shared folder: your own ones, or any for the staff (tested live).

		**Parameters**
		- fileIds : IDs of the files (up to 100).
		"""
		data = {"fileIdList": fileIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/shared-folder/files/batch-delete", data)).json()

	async def like_shared_file(self, fileId: str) -> dict[str, Any]:
		"""
		Like a file of the shared folder (tested live).

		**Parameters**
		- fileId : ID of the file.
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/shared-folder/files/{fileId}/vote", {"timestamp": int(time() * 1000)})).json()

	async def unlike_shared_file(self, fileId: str) -> dict[str, Any]:
		"""
		Take the like off a file of the shared folder (tested live).

		**Parameters**
		- fileId : ID of the file.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/shared-folder/files/{fileId}/vote")).json()

	async def get_shared_file_likes(self, fileId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Who liked a file of the shared folder (tested live).

		**Parameters**
		- fileId : ID of the file.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/shared-folder/files/{fileId}/voters?start={start}&size={size}")).json()
		return [resp.UserProfile(x) for x in data.get("userProfileList") or []]

	async def get_shared_file_comments(self, fileId: str, start: int = 0, size: int = 25) -> list[resp.Comment]:
		"""
		The comments of a file of the shared folder (tested live).

		**Parameters**
		- fileId : ID of the file.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/shared-folder/files/{fileId}/comment?start={start}&size={size}")).json()
		return [resp.Comment(x) for x in data.get("commentList") or []]

	async def comment_on_shared_file(self, fileId: str, message: str, replyTo: str | None = None) -> resp.Comment:
		"""
		Comment on a file of the shared folder, or answer a comment (tested live).

		**Parameters**
		- fileId : ID of the file.
		- message : Text of the comment.
		- replyTo : ID of the comment to answer.
		"""
		data: dict[str, Any] = {"content": message, "mediaList": [], "timestamp": int(time() * 1000)}
		if replyTo: data["respondTo"] = replyTo
		return resp.Comment((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/shared-folder/files/{fileId}/comment", data)).json()).get("comment") or {})

	async def delete_shared_file_comment(self, fileId: str, commentId: str) -> dict[str, Any]:
		"""
		Delete a comment of a file of the shared folder (tested live).

		**Parameters**
		- fileId : ID of the file.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/shared-folder/files/{fileId}/comment/{commentId}")).json()

	async def get_shared_folder(self, folderId: str) -> resp.SharedFolder:
		"""
		One folder of the shared folder: ``title``, ``description``, how many files and its covers (tested live).

		**Parameters**
		- folderId : ID of the folder.
		"""
		return resp.SharedFolder((await (await self.req.make_async_request("GET", f"/x{self.comId}/s/shared-folder/folders/{folderId}")).json()).get("folder") or {})

	async def get_folder_files(self, folderId: str, start: int = 0, size: int = 25) -> list[resp.SharedFile]:
		"""
		The files of one folder of the shared folder (tested live).

		**Parameters**
		- folderId : ID of the folder.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/shared-folder/folders/{folderId}/files?start={start}&size={size}")).json()
		return [resp.SharedFile(x) for x in data.get("fileList") or []]

	async def add_files_to_folder(self, folderId: str, fileIds: list[str], remove: bool = False) -> dict[str, Any]:
		"""
		Put files of the shared folder in one of its folders, or take them out; for who can
		manage the folders (by default, everyone) (tested live).

		**Parameters**
		- folderId : ID of the folder.
		- fileIds : IDs of the files.
		- remove : True to take them out of the folder (the files stay in the shared folder).
		"""
		data = {"action": "remove" if remove else "add", "fileIdList": fileIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/shared-folder/folders/{folderId}/files", data)).json()

	async def get_file_folders(self, fileId: str) -> list[resp.SharedFolder]:
		"""
		The folders a file of the shared folder is in (tested live).

		**Parameters**
		- fileId : ID of the file.
		"""
		return [resp.SharedFolder(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/shared-folder/files/{fileId}/joined-folders")).json()).get("folderList") or []]

	async def get_sticker_collection(self, collectionId: str) -> resp.StickerCollection:
		"""
		A sticker collection, with its stickers in ``stickerList`` (tested live).

		**Parameters**
		- collectionId : ID of the collection.
		"""
		return resp.StickerCollection((await (await self.req.make_async_request("GET", f"/x{self.comId}/s/sticker-collection/{collectionId}?includeStickers=true")).json()).get("stickerCollection") or {})

	async def get_my_sticker_collections(self, start: int = 0, size: int = 25) -> list[resp.StickerCollection]:
		"""
		The sticker collections the account made, active or not (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/sticker-collection?type=my-collection&includeStickers=true&start={start}&size={size}")).json()
		return [resp.StickerCollection(x) for x in data.get("stickerCollectionList") or []]

	async def create_sticker_collection(self, name: str, stickers: list[dict[str, Any]], description: str = "", iconIndex: int = 0) -> resp.StickerCollection:
		"""
		Make a sticker collection for the community (tested live). Returns the collection.

		**Parameters**
		- name : Name of the collection.
		- stickers : The stickers: ``{"name": ..., "icon": link of upload_media}``.
		- description : Description of the collection.
		- iconIndex : Which sticker is the icon of the collection.
		"""
		data = {"name": name, "description": description, "stickerList": stickers, "iconSourceStickerIndex": iconIndex, "timestamp": int(time() * 1000)}
		return resp.StickerCollection((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/sticker-collection", data)).json()).get("stickerCollection") or {})

	async def edit_sticker_collection(self, collectionId: str, name: str | None = None, description: str | None = None) -> resp.StickerCollection:
		"""
		Change the name or the description of a sticker collection of the account (tested live).
		Returns the collection.

		**Parameters**
		- collectionId : ID of the collection.
		- name : New name.
		- description : New description.
		"""
		data: dict[str, Any] = {"timestamp": int(time() * 1000)}
		if name is not None: data["name"] = name
		if description is not None: data["description"] = description
		return resp.StickerCollection((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/sticker-collection/{collectionId}", data)).json()).get("stickerCollection") or {})

	async def delete_sticker_collection(self, collectionId: str) -> dict[str, Any]:
		"""
		Delete a sticker collection of the account (tested live).

		**Parameters**
		- collectionId : ID of the collection.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/sticker-collection/{collectionId}")).json()

	async def activate_sticker_collection(self, collectionId: str, active: bool = True) -> dict[str, Any]:
		"""
		Put a sticker collection among the ones the account uses in chats, or take it out (tested live).

		**Parameters**
		- collectionId : ID of the collection.
		- active : False to take it out.
		"""
		accion = "activate" if active else "deactivate"
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/sticker-collection/{collectionId}/{accion}", {"timestamp": int(time() * 1000)})).json()

	async def add_sticker(self, collectionId: str, icon: str, name: str = "Sticker") -> resp.Sticker:
		"""
		Add a sticker to a collection of the account (tested live). Returns the sticker.

		**Parameters**
		- collectionId : ID of the collection.
		- icon : Link of the image (``upload_media``).
		- name : Name of the sticker.
		"""
		data = {"icon": icon, "name": name, "timestamp": int(time() * 1000)}
		return resp.Sticker((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/sticker-collection/{collectionId}/stickers", data)).json()).get("sticker") or {})

	async def delete_stickers(self, collectionId: str, stickerIds: list[str]) -> dict[str, Any]:
		"""
		Delete stickers of a collection of the account (tested live).

		**Parameters**
		- collectionId : ID of the collection.
		- stickerIds : IDs of the stickers.
		"""
		data = {"stickerIdList": stickerIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/sticker-collection/{collectionId}/stickers/batch-delete", data)).json()

	async def save_sticker(self, icon: str, name: str = "Sticker") -> resp.Sticker:
		"""
		Save a sticker seen in a chat in the personal collection of the account
		(``personal-<userId>``); only with Amino+ (tested live).

		**Parameters**
		- icon : Link of the image of the sticker.
		- name : Name of the sticker.
		"""
		data = {"icon": icon, "name": name, "timestamp": int(time() * 1000)}
		return resp.Sticker((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/sticker/save-as", data)).json()).get("sticker") or {})

	async def get_fan_club(self, userId: str) -> resp.FanClub:
		"""
		The fan club of a member, as the account sees it: ``fansStatus`` (1 if it is a fan),
		``isAutoRenew``, ``expiredTime`` and ``targetUserProfile`` (tested live).

		**Parameters**
		- userId : ID of the creator of the club.
		"""
		return resp.FanClub((await (await self.req.make_async_request("GET", f"/x{self.comId}/s/influencer/{userId}")).json()).get("fanClub") or {})

	async def get_fan_club_fans(self, userId: str, start: int = 0, size: int = 25) -> list[resp.Fan]:
		"""
		The fans of the club of a member, each one with ``fansUserProfile`` and ``expiredTime`` (tested live).

		**Parameters**
		- userId : ID of the creator of the club.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Fan(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/influencer/{userId}/fans?start={start}&size={size}")).json()).get("fanClubList") or []]

	async def get_my_fan_clubs(self, start: int = 0, size: int = 25) -> list[resp.FanClub]:
		"""
		The fan clubs the account is subscribed to in the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.FanClub(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/influencer/fans?start={start}&size={size}")).json()).get("fanClubList") or []]

	async def subscribe_fan_club(self, userId: str, autoRenew: bool = False) -> list[resp.FanClub]:
		"""
		Join the fan club of a member for 30 days; it costs the monthly fee of the club, in coins.

		Not tested live: it spends coins.

		**Parameters**
		- userId : ID of the creator of the club.
		- autoRenew : Keep it on after the 30 days (a saved wish: AltAmino does not renew yet).
		"""
		data = {"paymentContext": {"transactionId": str(uuid4()), "isAutoRenew": autoRenew}, "timestamp": int(time() * 1000)}
		return [resp.FanClub(x) for x in (await (await self.req.make_async_request("POST", f"/x{self.comId}/s/influencer/{userId}/subscribe", data)).json()).get("fanClubList") or []]

	async def set_fan_club_auto_renew(self, userId: str, autoRenew: bool) -> resp.FanClub:
		"""
		Change the renewal of a fan club the account is subscribed to.

		Not tested live: it spends coins.

		**Parameters**
		- userId : ID of the creator of the club.
		- autoRenew : True to renew it.
		"""
		data = {"paymentContext": {"isAutoRenew": autoRenew}, "timestamp": int(time() * 1000)}
		return resp.FanClub((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/influencer/{userId}/config", data)).json()).get("fanClub") or {})

	async def unsubscribe_fan_club(self, userId: str) -> dict[str, Any]:
		"""
		Leave a fan club; it can be done only after the paid month ends.

		Not tested live: it spends coins.

		**Parameters**
		- userId : ID of the creator of the club.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/influencer/{userId}/subscribe")).json()

	async def configure_my_fan_club(self, enabled: bool, monthlyFee: int) -> dict[str, Any]:
		"""
		Turn on or off the fan club of the account and change its fee, if a leader gave it one
		(tested live).

		**Parameters**
		- enabled : False to close it to new fans.
		- monthlyFee : Coins a month, from 1 to 500.
		"""
		data = {"enabled": enabled, "monthlyFee": monthlyFee, "timestamp": int(time() * 1000)}
		return (await (await self.req.make_async_request("POST", f"/x{self.comId}/s/influencer/creator-config", data)).json()).get("influencerInfo") or {}

	async def buy_store_item(self, objectId: str, objectType: int) -> resp.StoreItem:
		"""
		Buy something of the store of the community; it costs its price in coins (free ones too).

		Not tested live: it spends coins.

		**Parameters**
		- objectId : ID of the item (``refObjectId`` in ``get_community_store_items``).
		- objectType : 114 a sticker collection, 116 a chat bubble, 122 an avatar frame.
		"""
		data = {"objectId": objectId, "objectType": objectType, "timestamp": int(time() * 1000)}
		return resp.StoreItem((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/store/purchase", data)).json()).get("storeItem") or {})

	async def get_recommended_store_items(self, section: str = "avatar-frame", objectId: str | None = None, size: int = 25) -> list[resp.StoreItem]:
		"""
		Items of the store like another one, as the app shows under an item (tested live).

		**Parameters**
		- section : "avatar-frame", "chat-bubble" or "sticker".
		- objectId : ID of the item to compare with.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/store/recommend-items?sectionGroupId={section}&size={size}"
		if objectId: url += f"&objectId={objectId}"
		return [resp.StoreItem(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("storeItemList") or []]
