
from __future__ import annotations
from typing import Any
from time import time
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import resp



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
