
from __future__ import annotations
from typing import Any
from time import time
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import resp
from zarpa.utils import exceptions
from urllib.parse import quote



class GlobalUsersModule(AsyncBaseClass):



	async def follow(self, userId: str) -> dict[str, Any]:
		"""
		Follow an User or Multiple Users (tested live).

		**Parameters**
		- userId : ID of the User or List of IDs of the Users.
		"""
		

		return await (await self.req.make_async_request("POST", f"/g/s/user-profile/{userId}/member", headers={"Content-Type": "application/x-www-form-urlencoded"})).json()


	async def unfollow(self, userId: str) -> dict[str, Any]:
		"""
		Unfollow an User (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s/user-profile/{userId}/member/{self.userId}")).json()

	async def get_wallet_info(self) -> resp.WalletInfo:
		"""
		The coins of the account (the wallet is global, not per community) (tested live).
		"""
		return resp.WalletInfo(await (await self.req.make_async_request("GET", "/g/s/wallet")).json())

	async def get_global_user_info(self, userId: str) -> resp.UserProfile:
		"""
		The global profile of a user, the one outside the communities (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return resp.UserProfile((await (await self.req.make_async_request("GET", f"/g/s/user-profile/{userId}")).json()).get("userProfile") or {})

	async def get_coin_history(self, start: int = 0, size: int = 25) -> list[resp.WalletHistoryItem]:
		"""
		The coin movements of the account: ``changedCoins``, ``totalCoins``, ``sourceType``
		and ``createdTime`` (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.WalletHistoryItem(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/wallet/coin/history?start={start}&size={size}")).json()).get("coinHistoryList") or []]

	async def get_block_list(self) -> dict[str, Any]:
		"""
		Who the account has blocked (``blockedUidList``) and who has blocked the account
		(``blockerUidList``), in all AltAmino (tested live).
		"""
		data = await (await self.req.make_async_request("GET", "/g/s/block/full-list")).json()
		return {"blockedUidList": data.get("blockedUidList") or [], "blockerUidList": data.get("blockerUidList") or []}

	async def get_global_blocked_users(self, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The users the account has blocked, with their global profile (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/block?start={start}&size={size}")).json()).get("userProfileList") or []]

	async def get_global_followers(self, userId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The followers of the global profile of a user (tested live).

		**Parameters**
		- userId : ID of the User.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/user-profile/{userId}/member?start={start}&size={size}")).json()).get("userProfileList") or []]

	async def get_global_following(self, userId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Who the global profile of a user follows (tested live).

		**Parameters**
		- userId : ID of the User.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/user-profile/{userId}/joined?start={start}&size={size}")).json()).get("userProfileList") or []]

	async def get_global_visitors(self, start: int = 0, size: int = 25) -> list[resp.Visitor]:
		"""
		Who visited the global profile of the account: each one with ``profile`` and
		``visitTime`` (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Visitor(x) for x in (await (await self.req.make_async_request("GET", f"/g/s/user-profile/{self.userId}/visitors?start={start}&size={size}")).json()).get("visitors") or []]

	async def get_global_online_users(self, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Who is online in all AltAmino (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/live-layer?topic=ndtopic:g:online-members&start={start}&size={size}"
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("userProfileList") or []]

	async def get_account_basic_info(self) -> dict[str, Any]:
		"""
		The basic data of the account itself: ``age``, ``dateOfBirth``, ``gender`` and
		``country_code`` (tested live).
		"""
		return (await (await self.req.make_async_request("GET", "/g/s/persona/profile/basic")).json()).get("basicProfile") or {}

	async def get_push_settings(self) -> list[resp.PushSetting]:
		"""
		The push notification settings of the account (tested live).
		"""
		return [resp.PushSetting(x) for x in (await (await self.req.make_async_request("GET", "/g/s/account/push-settings")).json()).get("pushSettings") or []]

	async def get_affiliations(self) -> list[int]:
		"""
		The IDs of the communities the account is in (tested live).
		"""
		return (await (await self.req.make_async_request("GET", "/g/s/account/affiliations?type=active")).json()).get("affiliations") or []

	async def get_global_wall_comments(self, userId: str, sorting: str = "newest", start: int = 0, size: int = 25) -> list[resp.Comment]:
		"""
		The comments on the global wall of a profile (tested live).

		**Parameters**
		- userId : ID of the User.
		- sorting : "newest", "oldest" or "vote".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/g/s/user-profile/{userId}/g-comment?sort={sorting}&start={start}&size={size}"
		return [resp.Comment(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("commentList") or []]

	async def comment_on_global_wall(self, userId: str, message: str, replyTo: str | None = None) -> resp.Comment:
		"""
		Comment on the global wall of a profile, or answer a comment (tested live).

		**Parameters**
		- userId : ID of the User.
		- message : The comment.
		- replyTo : ID of another comment, to answer it.
		"""
		data = {"content": message, "mediaList": [], "eventSource": "UserProfileView", "timestamp": int(time() * 1000)}
		if replyTo: data["respondTo"] = replyTo
		return resp.Comment((await (await self.req.make_async_request("POST", f"/g/s/user-profile/{userId}/g-comment", data)).json()).get("comment") or {})

	async def delete_global_wall_comment(self, userId: str, commentId: str) -> dict[str, Any]:
		"""
		Delete a comment of the global wall of a profile (tested live).

		**Parameters**
		- userId : ID of the User.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s/user-profile/{userId}/g-comment/{commentId}")).json()

	async def change_amino_id(self, aminoId: str) -> dict[str, Any]:
		"""
		Change the Amino ID of the account (the name of its link); once a minute at most, and it
		fails if another account has an Amino ID that contains it.

		Not tested live: another account could take the old Amino ID meanwhile.

		**Parameters**
		- aminoId : The new Amino ID.
		"""
		data = {"aminoId": aminoId, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", "/g/s/account/change-amino-id", data)).json()


	#perfil global: visitas, cumpleaños, comunidades enlazadas

	async def get_recent_visitors(self) -> dict[str, Any]:
		"""
		The new visitors of the account, one row per community: ``communities`` (``community``,
		``count`` and the last ``userProfile``) and ``sum``, the total.

		Not tested live: new route of the server, checked against its source.
		"""
		return await (await self.req.make_async_request("GET", "/g/s/account/recent-visitors")).json()

	async def get_birthday(self) -> dict[str, Any]:
		"""
		The birthday the account saved (private to it), or an empty dict.

		Not tested live: new route of the server, checked against its source.
		"""
		return (await (await self.req.make_async_request("GET", "/g/s/persona/profile/birthday")).json()).get("birthday") or {}

	async def set_birthday(self, year: int, month: int, day: int) -> dict[str, Any]:
		"""
		Save the birthday of the account (private to it).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- year : Year.
		- month : Month, 1 to 12.
		- day : Day of the month.
		"""
		data = {"year": year, "month": month, "day": day}
		return await (await self.req.make_async_request("POST", "/g/s/persona/profile/birthday", data)).json()

	async def follow_users(self, userIds: list[str]) -> dict[str, Any]:
		"""
		Follow several people at once (globally), at most 50.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- userIds : IDs of the users.
		"""
		return await (await self.req.make_async_request("POST", "/g/s/persona/onboarding-following", {"followingUserIds": userIds})).json()

	async def link_community(self, comId: int) -> dict[str, Any]:
		"""
		Show one of the joined communities on the global profile.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- comId : ID of the community.
		"""
		return await (await self.req.make_async_request("POST", f"/g/s/user-profile/{self.userId}/linked-community/{comId}")).json()

	async def unlink_community(self, comId: int) -> dict[str, Any]:
		"""
		Stop showing a community on the global profile.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- comId : ID of the community.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s/user-profile/{self.userId}/linked-community/{comId}")).json()

	async def reorder_linked_communities(self, comIds: list[int]) -> dict[str, Any]:
		"""
		The order of the communities shown on the global profile.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- comIds : IDs of the linked communities, in the new order.
		"""
		return await (await self.req.make_async_request("POST", f"/g/s/user-profile/{self.userId}/linked-community/reorder", {"ndcIds": comIds})).json()

	async def get_card_color_options(self) -> dict[str, Any]:
		"""
		The colors for the profile card: ``presets`` and ``customAllowed`` (with Amino+).

		Not tested live: new route of the server, checked against its source.
		"""
		return await (await self.req.make_async_request("GET", "/g/s/user-profile/me/card-color/options")).json()

	#matrimonio

	async def get_marriage(self, userId: str | None = None) -> dict[str, Any] | None:
		"""
		The marriage of someone (``id``, ``since``, ``daysTogether`` and ``partner``), or None.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- userId : ID of the user; the account if not given.
		"""
		return (await (await self.req.make_async_request("GET", f"/g/s/marriage/user/{userId or self.userId}")).json()).get("marriage")

	async def get_marriage_proposals(self) -> dict[str, Any]:
		"""
		The pending proposals: ``incoming`` (to the account) and ``outgoing`` (sent by it).

		Not tested live: new route of the server, checked against its source.
		"""
		data = await (await self.req.make_async_request("GET", "/g/s/marriage/proposals")).json()
		return {"incoming": data.get("incoming") or [], "outgoing": data.get("outgoing") or []}

	async def propose_marriage(self, userId: str, message: str = "") -> dict[str, Any]:
		"""
		Propose marriage to someone (the ``proposal``).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- userId : ID of the user.
		- message : A few words, at most 140 characters.
		"""
		data: dict[str, Any] = {"uid": userId}
		if message: data["message"] = message
		return (await (await self.req.make_async_request("POST", "/g/s/marriage/proposal", data)).json()).get("proposal") or {}

	async def answer_marriage_proposal(self, proposalId: str, action: str = "accept") -> dict[str, Any]:
		"""
		Accept or decline a proposal made to the account, or cancel one it made.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- proposalId : ``id`` of the proposal (``get_marriage_proposals``).
		- action : "accept", "decline" or "cancel".
		"""
		return await (await self.req.make_async_request("POST", f"/g/s/marriage/proposal/{proposalId}/{action}")).json()

	async def divorce(self) -> dict[str, Any]:
		"""
		End the marriage of the account.

		Not tested live: new route of the server, checked against its source.
		"""
		return await (await self.req.make_async_request("POST", "/g/s/marriage/divorce")).json()

	#música del perfil

	async def search_music(self, query: str) -> list[dict[str, Any]]:
		"""
		Search songs for the profile music (at most 20).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- query : What to search.
		"""
		return (await (await self.req.make_async_request("GET", f"/g/s/music/search?q={quote(query)}")).json()).get("trackList") or []

	async def get_youtube_music(self, videoId: str) -> dict[str, Any]:
		"""
		The audio of a YouTube video for the profile music (the server prepares it first).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- videoId : ID of the YouTube video.
		"""
		return (await (await self.req.make_async_request("GET", f"/g/s/music/youtube/{videoId}")).json()).get("youtube") or {}

	async def get_youtube_video(self, videoId: str) -> dict[str, Any]:
		"""
		A YouTube video through the server (to play it in the app); the server prepares it first.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- videoId : ID of the YouTube video.
		"""
		return (await (await self.req.make_async_request("GET", f"/g/s/media/youtube/{videoId}")).json()).get("youtube") or {}

	async def set_music_clip(self, startMs: int | None, endMs: int | None = None) -> dict[str, Any]:
		"""
		Loop only a part of the profile music, or the whole song again.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- startMs : Where the part starts, in milliseconds; None for the whole song.
		- endMs : Where it ends, in milliseconds.
		"""
		data = {"startMs": startMs, "endMs": endMs}
		return await (await self.req.make_async_request("POST", "/g/s/user-profile/me/music/clip", data)).json()

	async def report_music(self, userId: str, reason: str, note: str = "") -> dict[str, Any]:
		"""
		Report the profile music of someone.

		Not tested live: it sends a real report.

		**Parameters**
		- userId : ID of the user.
		- reason : "spam", "inappropriate", "copyright", "hate" or "other".
		- note : What happened, at most 300 characters.
		"""
		data: dict[str, Any] = {"reason": reason}
		if note: data["note"] = note
		return await (await self.req.make_async_request("POST", f"/g/s/user-profile/{userId}/music/report", data)).json()

	#Amino+ y tienda de monedas

	async def get_plus_features(self) -> dict[str, bool]:
		"""
		Which features need Amino+ (``True``) and which are free.

		Not tested live: new route of the server, checked against its source.
		"""
		return (await (await self.req.make_async_request("GET", "/g/s/plus-features")).json()).get("features") or {}

	async def get_plus_access(self) -> dict[str, Any]:
		"""
		What the account may use now: ``access`` (feature: True or False) and ``note``.

		Not tested live: new route of the server, checked against its source.
		"""
		return await (await self.req.make_async_request("GET", "/g/s/plus-features/me")).json()

	async def get_wallet_products(self) -> list[dict[str, Any]]:
		"""
		The coin packs on sale.

		Not tested live: new route of the server, checked against its source.
		"""
		return (await (await self.req.make_async_request("GET", "/g/s/wallet/product")).json()).get("productList") or []

	async def account_exists(self, email: str) -> bool:
		"""
		Whether there is an account with that e-mail.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- email : The e-mail.
		"""
		try:
			await self.req.make_async_request("POST", "/g/s/auth/account_exist_check", {"email": email})
		except exceptions.AccountDoesntExist:
			return False
		return True
