
from __future__ import annotations
from typing import Any
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import args, resp
from zarpa import exceptions
from zarpa.utils.generators import Generator

from uuid import uuid4
from time import time


class CommunityUsersModule(AsyncBaseClass):
	comId: str | int | None

	async def follow(self, userId: str | list[Any]) -> dict[str, Any] | list[Any]:
		"""
		Follow an User or Multiple Users (tested live).

		**Parameters**
		- userId : ID of the User or List of IDs of the Users.
		"""
		
		if isinstance(userId, str):
			return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{userId}/member", headers={"Content-Type": "application/x-www-form-urlencoded"})).json()
		elif isinstance(userId, list):
			#the server has no endpoint to follow several users at once ("Function does not
			#exists"), so they are followed one by one
			return [await self.follow(uid) for uid in userId]
		else: raise exceptions.WrongType(f"userId: {type(userId)}")

	async def unfollow(self, userId: str) -> dict[str, Any]:
		"""
		Unfollow an User (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/user-profile/{userId}/member/{self.userId}")).json()

	async def block(self, userId: str) -> dict[str, Any]:
		"""
		Block an User.

		Not tested live: blocking removes the follows of both accounts.

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("POST",  f"/x{self.comId}/s/block/{userId}")).json()

	async def unblock(self, userId: str) -> dict[str, Any]:
		"""
		Unblock an User.

		Not tested live: blocking removes the follows of both accounts.

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("DELETE",  f"/x{self.comId}/s/block/{userId}")).json()


	async def get_all_users(self, type: str = args.UsersTypes.Recent, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Get info about all members (tested live).

		**Parameters**
		- type: str
			- use ``amino.arguments.UsersTypes``
		- start: int = 0
			- start pos
		- size: int = 25
			- how much you want to get
		"""
		if type not in args.UsersTypes.all:raise exceptions.WrongType(f"type: {type} not in {args.UsersTypes.all}")
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile?type={type}&start={start}&size={size}")).json())["userProfileList"]
		return [resp.UserProfile(x) for x in result]


	async def get_user_info(self, userId: str) -> resp.UserProfile:
		"""
		Information of an User (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return resp.UserProfile(await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile/{userId}")).json())

	async def search_users(self, nickname: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Searching users by nickname (tested live).

		**Parameters**
		- nickname : user nickname
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile?type=name&q={nickname}&start={start}&size={size}")).json())["userProfileList"]
		return [resp.UserProfile(x) for x in result]

	async def get_online_users(self, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The members who are online in the community now (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/live-layer?topic=ndtopic:x{self.comId}:online-members&start={start}&size={size}")).json()).get("userProfileList") or []
		return [resp.UserProfile(x) for x in result]

	async def get_user_followers(self, userId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The members who follow someone in the community (tested live).

		**Parameters**
		- userId : ID of the user.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile/{userId}/member?start={start}&size={size}")).json()).get("userProfileList") or []
		return [resp.UserProfile(x) for x in result]

	async def get_user_following(self, userId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The members someone follows in the community (tested live).

		**Parameters**
		- userId : ID of the user.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile/{userId}/joined?start={start}&size={size}")).json()).get("userProfileList") or []
		return [resp.UserProfile(x) for x in result]

	async def comment_on_wall(self, userId: str, message: str, replyTo: str | None = None) -> resp.Comment:
		"""
		Comment on the wall of a profile; it returns the comment, with the ``commentId`` that
		``delete_wall_comment`` needs (tested live).

		**Parameters**
		- userId : ID of the User.
		- message : The comment (Amino formatting like [C] or [B] works).
		- replyTo : ID of another comment, to answer it.
		"""
		data = {"content": message, "mediaList": [], "eventSource": "UserProfileView", "timestamp": int(time() * 1000)}
		if replyTo: data["respondTo"] = replyTo
		return resp.Comment((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{userId}/comment", data)).json()).get("comment") or {})

	async def get_wall_comments(self, userId: str, sorting: str = "newest", start: int = 0, size: int = 25) -> list[resp.Comment]:
		"""
		Comments on the wall of a profile (tested live).

		**Parameters**
		- userId : ID of the User.
		- sorting : "newest", "oldest" or "vote".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		#en el ámbito global el muro se lee en g-comment (los comentarios se escriben igual)
		comment = "g-comment" if str(self.comId) == "0" else "comment"
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile/{userId}/{comment}?sort={sorting}&start={start}&size={size}")).json())["commentList"]
		return [resp.Comment(x) for x in result]

	async def edit_bio(self, content: str, userId: str | None = None) -> dict[str, Any]:
		"""
		Change the bio (the text of the profile) in this community (tested live).

		**Parameters**
		- content : The new bio.
		- userId : ID of the User (by default, the account).
		"""
		data = {"content": content, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{userId or self.userId}", data)).json()

	async def set_online_status(self, online: bool = True, duration: int = 86400) -> dict[str, Any]:
		"""
		The "online" switch of the profile (the green dot). Being in the list of online
		members is separate: it goes through the websocket (``online()``) (tested live).

		**Parameters**
		- online : True to show as online, False to hide it.
		- duration : Seconds it lasts.
		"""
		data = {"onlineStatus": 1 if online else 2, "duration": duration, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{self.userId}/online-status", data)).json()

	async def get_visitors(self, start: int = 0, size: int = 25) -> list[resp.Visitor]:
		"""
		Who visited the profile of the account: each one with ``profile`` and ``visitTime``
		(tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Visitor(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile/{self.userId}/visitors?start={start}&size={size}")).json()).get("visitors") or []]

	async def get_blocked_users(self, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The users the account has blocked (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/block?start={start}&size={size}")).json()).get("userProfileList") or []]

	async def get_featured_users(self, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The featured members of the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile?type=featured&start={start}&size={size}")).json()).get("userProfileList") or []]

	async def get_chatting_users(self, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The members who are chatting right now (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/live-layer?topic=ndtopic:x{self.comId}:users-chatting&start={start}&size={size}"
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("userProfileList") or []]

	async def delete_wall_comment(self, userId: str, commentId: str) -> dict[str, Any]:
		"""
		Delete a comment of the wall of a profile (tested live).

		**Parameters**
		- userId : ID of the owner of the wall.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/user-profile/{userId}/comment/{commentId}")).json()

	async def edit_profile(
		self,
		nickname: str | None = None,
		icon: str | None = None,
		content: str | None = None,
		backgroundColor: str | None = None,
		backgroundImage: str | None = None,
		gallery: list[str] | None = None,
	) -> resp.UserProfile:
		"""
		Change the profile of the account in this community; what is None is left as it is
		(tested live: name, picture, bio, background color and image, and gallery).

		AltAmino saves the background color and the background image together: sending one
		without the other deletes the other. This function reads the profile first and keeps
		the one you do not change.

		**Parameters**
		- nickname : The new name.
		- icon : Link of the new picture (the ``mediaValue`` that ``upload_media`` gives).
		- content : The new bio.
		- backgroundColor : Color of the profile background, like ``"#ECCA41"``.
		- backgroundImage : Link of the background image (``upload_media``); "" to remove it.
		- gallery : Links of the pictures of the profile gallery, in order (AltAmino does not let
		  empty it: an empty list leaves it as it is).
		"""
		data: dict[str, Any] = {"timestamp": int(time() * 1000)}
		if nickname is not None: data["nickname"] = nickname
		if icon is not None: data["icon"] = icon
		if content is not None: data["content"] = content
		if gallery is not None: data["mediaList"] = [[100, link, None] for link in gallery]
		extensions: dict[str, Any] = {}
		if backgroundColor is not None or backgroundImage is not None:
			#el color y la imagen van juntos: lo que no se cambia se copia del perfil actual
			actual = ((await self.get_user_info(self.userId or "")).extensions or {}).get("style") or {}
			style: dict[str, Any] = {"backgroundColor": actual.get("backgroundColor") if backgroundColor is None else backgroundColor}
			if backgroundImage is None:
				if actual.get("backgroundMediaList"): style["backgroundMediaList"] = actual["backgroundMediaList"]
			elif backgroundImage:
				style["backgroundMediaList"] = [[100, backgroundImage, None]]
			extensions["style"] = style
		if extensions: data["extensions"] = extensions
		return resp.UserProfile((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{self.userId}", data)).json()).get("userProfile") or {})

	async def get_banned_users(self, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The banned members of the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile?type=banned&start={start}&size={size}")).json()).get("userProfileList") or []]

	async def get_live_layer_users(self, topic: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Who is doing something right now (tested live). ``get_online_users`` and
		``get_chatting_users`` are two of these.

		**Parameters**
		- topic : "online-members", "users-chatting" or "users-browsing-blogs".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/live-layer?topic=ndtopic:x{self.comId}:{topic}&start={start}&size={size}"
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("userProfileList") or []]

	async def get_wall_comment_replies(self, userId: str, commentId: str, start: int = 0, size: int = 25) -> list[resp.Comment]:
		"""
		The replies to a comment on the wall of a profile (tested live).

		**Parameters**
		- userId : ID of the User.
		- commentId : ID of the comment.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/user-profile/{userId}/comment/{commentId}?start={start}&size={size}"
		return [resp.Comment(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("commentList") or []]

	async def edit_wall_comment(self, userId: str, commentId: str, message: str) -> resp.Comment:
		"""
		Change the text of a comment the account wrote on a wall (tested live).

		**Parameters**
		- userId : ID of the User of the wall.
		- commentId : ID of the comment.
		- message : The new text.
		"""
		data = {"content": message, "mediaList": [], "timestamp": int(time() * 1000)}
		return resp.Comment((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{userId}/comment/{commentId}", data)).json()).get("comment") or {})

	async def like_wall_comment(self, userId: str, commentId: str) -> dict[str, Any]:
		"""
		Like a comment on the wall of a profile (tested live).

		**Parameters**
		- userId : ID of the User of the wall.
		- commentId : ID of the comment.
		"""
		data = {"value": 1, "eventSource": "UserProfileView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{userId}/comment/{commentId}/vote", data)).json()

	async def unlike_wall_comment(self, userId: str, commentId: str) -> dict[str, Any]:
		"""
		Remove the like of a comment on the wall of a profile (tested live).

		**Parameters**
		- userId : ID of the User of the wall.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/user-profile/{userId}/comment/{commentId}/vote")).json()

	async def get_wall_comment_likes(self, userId: str, commentId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Who liked a comment on the wall of a profile (tested live).

		**Parameters**
		- userId : ID of the User of the wall.
		- commentId : ID of the comment.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/user-profile/{userId}/comment/{commentId}/vote?start={start}&size={size}"
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("userProfileList") or []]

	async def get_achievements(self, userId: str) -> dict[str, Any]:
		"""
		The achievements of a profile: ``numberOfPostsCreated``, ``numberOfMembersCount``
		(followers), ``secondsSpentOfLast24Hours`` and ``secondsSpentOfLast7Days`` (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile/{userId}/achievements")).json()).get("achievements") or {}
