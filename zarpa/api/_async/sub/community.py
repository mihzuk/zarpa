from __future__ import annotations
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import args, resp
from zarpa import exceptions

from time import time
from typing import IO

from zarpa.utils.media import read_media
from zarpa.utils.pagination import Page
from urllib.parse import quote


class CommunityModule(AsyncBaseClass):
	comId: str | int | None

	async def upload_media(self, file: bytes | IO, fileType: str | None = None) -> resp.MediaObject:
		"""
		Upload an image or an audio to the AltAmino servers. The link is in ``mediaValue``
		(for example, for ``post_blog(images=[...])``).

		**Parameters**
		- file : The bytes, or a file opened in binary mode.
		- fileType : image/jpeg, image/png, image/gif, audio/aac. Required with bytes.
		"""
		content, fileType = read_media(file, fileType)
		return resp.MediaObject(await (await self.req.make_async_request("POST", "/g/s/media/upload", content, headers={"Content-Type": fileType})).json())

	async def check_in(self, timezone: int = 0, comId: str | int | None = None) -> dict:
		"""
		Daily check-in in the community, like the button in the app.

		**Parameters**
		- timezone : Difference with UTC in minutes (for example -300 for UTC-5).
		"""
		data = {"timezone": timezone, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/check-in", data)).json()

	async def play_lottery(self, timezone: int = 0, comId: str | int | None = None) -> dict:
		"""
		Play the check-in lottery (once a day). The prize is in ``lotteryLog.awardValue``.

		**Parameters**
		- timezone : Difference with UTC in minutes.
		"""
		data = {"timezone": timezone, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/check-in/lottery", data)).json()

	async def get_leaderboard(self, type: int = args.LeaderboardTypes.Day, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.UserProfile]:
		"""
		Community leaderboard.

		**Parameters**
		- type : ``args.LeaderboardTypes`` (Day, Week, Reputation, Check, Quiz).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		if type not in args.LeaderboardTypes.all: raise exceptions.WrongType(type)
		result = (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/leaderboard?rankingType={type}&start={start}&size={size}")).json())["userProfileList"]
		return [resp.UserProfile(x) for x in result]

	async def get_notices(self, status: int = 1, start: int = 0, size: int = 25, comId: str | int | None = None, type: str = "usersV2") -> list[dict]:
		"""
		Staff notices for the account (for example an invitation to become curator or leader).

		**Parameters**
		- status : 1 for the pending ones.
		- start : Where to start the list.
		- size : Size of the list.
		- type : "usersV2" (notices for the account) or "management" (notices of the staff management).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/notice?type={type}&status={status}&start={start}&size={size}")).json())["noticeList"]

	async def accept_notice(self, noticeId: str, comId: str | int | None = None) -> dict:
		"""
		Accept a notice, like the "Accept" button (for example a curator invitation).
		The server only accepts it with an empty form body.

		**Parameters**
		- noticeId : ID of the notice (from ``get_notices``).
		"""
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/notice/{noticeId}/accept", headers={"Content-Type": "application/x-www-form-urlencoded"})).json()

	async def get_notifications_page(self, size: int = 25, pageToken: str | None = None, comId: str | int | None = None) -> Page[dict]:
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

	async def mark_notifications_read(self, comId: str | int | None = None) -> dict:
		"""
		Mark all the notifications of the account in the community as read (tested live).
		"""
		data = {"timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/notification/checked", data)).json()

	async def get_community_stats(self, comId: str | int | None = None) -> dict:
		"""
		The numbers of the community: totalMembers, dailyActiveMembers, monthlyActiveMembers,
		newMembersToday, totalPostsCreated, totalTimeSpent (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/stats")).json()).get("communityStats") or {}

	async def get_shared_files(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict]:
		"""
		The latest files of the shared folder of the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/shared-folder/files?type=latest&start={start}&size={size}")).json()).get("fileList") or []

	async def get_staff_stats(self, comId: str | int | None = None) -> list[resp.UserProfile]:
		"""
		The activity of the staff: each one with ``adminLogCountIn7Days`` and
		``avgDailySpendTimeIn7Days`` in its data (tested live). Only for the staff.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/stats/moderation")).json()
		return [resp.UserProfile(x) for x in data.get("userProfileList") or data.get("userList") or []]

	async def get_guidelines(self, comId: str | int | None = None) -> dict:
		"""
		The rules of the community, the ones in the app: ``content`` and ``mediaList`` (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/guideline")).json()).get("communityGuideline") or {}

	async def get_community_configuration(self, comId: str | int | None = None) -> dict:
		"""
		The configuration of the community: ``appearance``, ``general``, ``module`` and ``page``
		(tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/configuration")).json()).get("configuration") or {}

	async def get_block_list(self, comId: str | int | None = None) -> dict:
		"""
		Who the account has blocked (``blockedUidList``) and who has blocked the account
		(``blockerUidList``), in the community (tested live).
		"""
		data = await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/block/full-list")).json()
		return {"blockedUidList": data.get("blockedUidList") or [], "blockerUidList": data.get("blockerUidList") or []}

	async def get_live_layers(self, comId: str | int | None = None) -> list[dict]:
		"""
		How many people are doing each thing in the community right now: one entry per
		``topic`` (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/live-layer/homepage?v=2")).json()).get("liveLayerList") or []

	async def get_shared_folders(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict]:
		"""
		The folders of the shared folder of the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/shared-folder/folders?start={start}&size={size}")).json()).get("folderList") or []

	async def get_shared_folder_stats(self, comId: str | int | None = None) -> dict:
		"""
		How many files and folders the shared folder of the community has (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/shared-folder/stats")).json()).get("stats") or {}

	async def get_chat_bubble_templates(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict]:
		"""
		The templates to make your own chat bubble in the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/chat/chat-bubble/templates?start={start}&size={size}")).json()).get("templateList") or []

	async def get_chat_bubble(self, bubbleId: str, comId: str | int | None = None) -> dict:
		"""
		The details of a chat bubble (tested live).

		**Parameters**
		- bubbleId : ID of the bubble.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/chat/chat-bubble/{bubbleId}")).json()).get("chatBubble") or {}

	async def get_avatar_frame(self, frameId: str, comId: str | int | None = None) -> dict:
		"""
		The details of an avatar frame (tested live).

		**Parameters**
		- frameId : ID of the frame.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/avatar-frame/{frameId}")).json()).get("avatarFrame") or {}

	async def get_community_stickers(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict]:
		"""
		The sticker collections shared by the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{comId or self.comId}/s/sticker-collection?type=community-shared&start={start}&size={size}"
		return (await (await self.req.make_async_request("GET", url)).json()).get("stickerCollectionList") or []

	async def get_community_store_items(self, section: str = "avatar-frame", start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict]:
		"""
		What the store sells inside the community (tested live).

		**Parameters**
		- section : "avatar-frame" or "chat-bubble".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{comId or self.comId}/s/store/items?sectionGroupId={section}&start={start}&size={size}"
		return (await (await self.req.make_async_request("GET", url)).json()).get("storeItemList") or []

	async def get_community_store_sections(self, comId: str | int | None = None) -> list[dict]:
		"""
		The sections of the store inside the community (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/store/sections")).json()).get("storeSectionList") or []

	async def get_avatar_frames(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict]:
		"""
		The avatar frames the account has (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/avatar-frame?start={start}&size={size}")).json()).get("avatarFrameList") or []

	async def apply_avatar_frame(self, frameId: str, comId: str | int | None = None) -> dict:
		"""
		Put on one of the account's avatar frames in the community; the profile shows it in
		``iconFrameId`` (tested live). The frames are in ``get_avatar_frames``.

		**Parameters**
		- frameId : ID of the frame.
		"""
		data = {"frameId": frameId, "applyToAll": 0, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/avatar-frame/apply", data)).json()

	async def get_chat_bubbles(self, comId: str | int | None = None) -> list[dict]:
		"""
		The chat bubbles the account has; the one in use is ``currentSelectedBubbleId`` (tested live).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/chat/chat-bubble?type=all-my-bubbles")).json()).get("chatBubbleList") or []

	async def get_sticker_collections(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict]:
		"""
		The sticker collections the account has active (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/sticker-collection?includeStickers=false&type=my-active-collection&start={start}&size={size}")).json()).get("stickerCollectionList") or []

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

	async def report(self, objectId: str, objectType: int, reason: int = 200, message: str = "", parentId: str | None = None, parentType: int | None = None) -> dict:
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
		data: dict = {"objectId": objectId, "objectType": objectType, "flagType": reason, "message": message, "timestamp": int(time() * 1000)}
		if parentId: data["parentId"] = parentId
		if parentType is not None: data["parentType"] = parentType
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/flag", data)).json()

	async def get_official_guidelines(self, language: str = "es") -> dict:
		"""
		The rules of AltAmino for every community: ``content`` and ``mediaList`` (tested live).

		**Parameters**
		- language : Language of the text ("es", "en"...).
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/community/official-guideline?language={language}")).json()
		return data.get("officialGuideline") or {}

	async def get_my_status(self) -> dict:
		"""
		How the account is in the community: ``hasCheckInToday``, ``consecutiveCheckInDays``,
		``canPlayLottery``, ``userProfile`` and, for the staff, the pending work in
		``communityGeneralCheckResult`` (tested live).
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/community/general-check")).json()
		return {key: value for key, value in data.items() if not key.startswith("api:")}

	async def get_check_in_stats(self, userId: str | None = None, timezone: int = 0) -> dict:
		"""
		The check-in streak of a member: ``consecutiveCheckInDays`` and ``brokenStreaks`` (tested live).

		**Parameters**
		- userId : ID of the User; by default, the account.
		- timezone : Minutes from UTC of the day to count.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/check-in/stats/{userId or self.userId}?timezone={timezone}")).json()
		return {key: data.get(key) for key in ("consecutiveCheckInDays", "brokenStreaks")}

	async def get_check_in_history(self, startTime: int, stopTime: int | None = None, timezone: int = 0) -> dict:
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

	async def repair_check_in(self, method: int = 1) -> dict:
		"""
		Fill the last day without check-in, to keep the streak. It costs coins (30, see
		``get_check_in_history``) or, with Amino+, is free once a month.

		**Parameters**
		- method : 1 to pay with coins, 2 with Amino+.
		"""
		data = {"repairMethod": method, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/check-in/repair", data)).json()

	async def delete_notification(self, notificationId: str) -> dict:
		"""
		Delete one notification of the account in the community (tested live).

		**Parameters**
		- notificationId : ID of the notification (``get_notifications_page``).
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/notification/{notificationId}")).json()

	async def clear_notifications(self) -> dict:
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

	async def add_to_quick_access(self, userId: str) -> dict:
		"""
		Put a member in the quick access of the account (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-group/quick-access/{userId}", {"timestamp": int(time() * 1000)})).json()

	async def remove_from_quick_access(self, userId: str) -> dict:
		"""
		Take a member out of the quick access of the account (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/user-group/quick-access/{userId}")).json()

	async def reorder_quick_access(self, userIds: list[str]) -> dict:
		"""
		Order the quick access of the account: the members of the list go first, in that order (tested live).

		**Parameters**
		- userIds : IDs of the members.
		"""
		data = {"uidList": userIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-group/quick-access/position", data)).json()
