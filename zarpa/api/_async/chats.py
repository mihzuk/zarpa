from __future__ import annotations
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import args, resp
from base64 import b64encode


from typing import Any, BinaryIO
from mimetypes import guess_type
from urllib.parse import quote
from zarpa.utils import exceptions


class GlobalChatsModule(AsyncBaseClass):

	async def get_my_chats(self, start: int = 0, size: int = 25) -> list[resp.Chat]:
		"""
		List of Chats the account is in (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.

		"""
		result = (await (await self.req.make_async_request("GET", f"/g/s/chat/thread?type=joined-me&start={start}&size={size}")).json())["threadList"]
		return [resp.Chat(x) for x in result]

	async def get_recent_chats(self, start: int = 0, size: int = 25) -> list[resp.Chat]:
		"""
		The chats of the account in every community at once (and the global ones), newest
		activity first. It includes the chats the account was invited to and has not joined
		yet: their ``membershipStatus`` is 2 (1: member). Each chat says its community in ``comId``.

		Not tested live: same request as get_my_chats, with the type that covers every community.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list (at most 100).
		"""
		result = (await (await self.req.make_async_request("GET", f"/g/s/chat/thread?type=recent&start={start}&size={size}")).json()).get("threadList") or []
		return [resp.Chat(x) for x in result]

	async def get_chat_invitations(self, start: int = 0, size: int = 100) -> list[resp.Chat]:
		"""
		The chats the account was invited to and has not joined yet, in every community. To
		accept one: ``client.get_community_client(chat.comId).join_chat(chat.chatId)``; to turn
		it down: ``leave_chat`` the same way. Who invited is not in the list (only in the live
		event ``wsEvent.on_chat_invite``); ``chat.author`` is the host of the chat.

		AltAmino has no invitations to communities as notifications: to bring an account into a
		community, use an invitation link (``create_invite_link``) and ``join_community(comId,
		invitationId)``.

		Not tested live: it filters get_recent_chats.

		**Parameters**
		- start : Where to start the list of chats that is filtered.
		- size : How many chats are looked at (at most 100).
		"""
		return [chat for chat in await self.get_recent_chats(start, size) if chat.membershipStatus == 2]


	async def get_chat(self, chatId: str) -> resp.Chat:
		"""
		Get the Chat Object from an Chat ID.

		Not tested live: the bot account used for the live tests has no global chats; it is the same request as in a community.

		**Parameters**
		- chatId : ID of the Chat.
		"""
		return resp.Chat(await (await self.req.make_async_request("GET", f"/g/s/chat/thread/{chatId}")).json())

	async def get_chat_users(self, chatId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Getting users in chat. 

		Not tested live: the bot account used for the live tests has no global chats; it is the same request as in a community.

		**Parameters**:
		- chatId : ID of the Chat.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/g/s/chat/thread/{chatId}/member?cv=1.2&type=default&start={start}&size={size}")).json())["memberList"]
		return [resp.UserProfile(x) for x in result]


	async def join_chat(self, chatId: str) -> resp.BaseObject:
		"""
		Join an Chat.

		Not tested live: the bot account used for the live tests has no global chats; it is the same request as in a community.

		**Parameters**
		- chatId : ID of the Chat.
		"""
		return resp.BaseObject(await (await self.req.make_async_request("POST", f"/g/s/chat/thread/{chatId}/member/{self.userId}", headers={"Content-Type": "application/x-www-form-urlencoded"})).json())

	async def leave_chat(self, chatId: str) -> resp.BaseObject:
		"""
		Leave an Chat.

		Not tested live: the bot account used for the live tests has no global chats; it is the same request as in a community.

		**Parameters**
		- chatId : ID of the Chat.
		"""
		return resp.BaseObject(await (await self.req.make_async_request("DELETE", f"/g/s/chat/thread/{chatId}/member/{self.userId}", headers={"Content-Type": "application/x-www-form-urlencoded"})).json())
	


	async def send_message(self, chatId: str, message: str, replyId: str | None = None, mentionUserIds: list[Any] | None = None,
	                       extensions: dict[str, Any] | None = None, diceLanguage: str | None = None) -> resp.Message:
		"""
		Send a text message to a chat; ``mentionUserIds`` mentions members, ``replyId`` answers a
		message, ``extensions`` adds AltAmino message extensions and ``diceLanguage`` picks the
		language (``"es"``, ``"en"``, ``"pt"`` or ``"fr"``) for server dice commands like
		``/dado`` or ``/coin``.

		Not tested live: the bot account used for the live tests has no global chats; it is the same request as in a community.
		"""
		message = message.replace("<@", "‎‏").replace("@>", "‬‭")

		data: dict[str, Any] = {
		"type": args.MessageTypes.Text,
		"content": message,
		"attachedObject": None,
		"uid": self.userId
		}

		if replyId:data["replyMessageId"] = replyId
		if diceLanguage:data["altaminoDiceLanguage"] = diceLanguage
		if mentionUserIds or extensions:
			ext = dict(extensions or {})
			if mentionUserIds:
				ext["mentionedArray"] = [{"uid": mention_uid} for mention_uid in mentionUserIds]
			data["extensions"] = ext

		return resp.Message(await (await self.req.make_async_request("POST",  f"/g/s/chat/thread/{chatId}/message", data)).json())



	async def send_sticker(self, chatId: str, stickerId: str) -> resp.Message:
		"""
		Send a sticker to a chat (``stickerId`` of a sticker collection the account has).

		Not tested live: the bot account used for the live tests has no global chats; it is the same request as in a community.
		"""
		data = {
		"type": args.MessageTypes.Sticker,
		#"clientRefId": clientrefid(),
		"uid": self.userId,
		"stickerId": stickerId
		}

		return resp.Message(await (await self.req.make_async_request("POST",  f"/g/s/chat/thread/{chatId}/message", data)).json())

	async def send_media(self, chatId: str, file: BinaryIO, fileType: str | None = None, mediaUhqEnabled: bool = False) -> resp.Message:
		"""
		Send an image, a GIF or an audio file (an open file in binary mode) to a chat.

		Not tested live: the bot account used for the live tests has no global chats; it is the same request as in a community.
		"""
		if fileType is None:
			fileType = guess_type(file.name)[0]

		data = {
			"type": args.MessageTypes.Text,
			"content": None,
			#"clientRefId": clientrefid(),
			"attachedObject": None,
			"mediaUploadValueContentType": fileType,
			"uid": self.userId
			}


		data["mediaUploadValue"] = b64encode(file.read()).decode()
		if fileType == args.UploadType.audio:
			#TODO FIX
			data["type"] =  args.MessageTypes.Voice
			data["mediaType"] = 110
		elif fileType in [
			args.UploadType.gif,
			args.UploadType.image_jpeg,
			args.UploadType.image_jpg,
			args.UploadType.image_png]:
			data["mediaUhqEnabled"] = mediaUhqEnabled
			data["mediaType"] = 100

		return resp.Message(await (await self.req.make_async_request("POST",  f"/g/s/chat/thread/{chatId}/message", data)).json())


	#lo nuevo de los chats: reacciones, propinas, anfitrión, llamadas

	async def get_reaction_users(self, chatId: str, messageId: str, key: str | None = None, start: int = 0, size: int = 30) -> dict[str, Any]:
		"""
		Who reacted to a message: ``userProfileList`` and ``hasMore``.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		- messageId : ID of the message.
		- key : Only who used this reaction.
		- start : Where to start the list.
		- size : Size of the list, at most 50.
		"""
		url = f"/g/s/chat/thread/{chatId}/message/{messageId}/reaction-users?start={start}&size={size}"
		if key: url += f"&key={quote(key)}"
		return await (await self.req.make_async_request("GET", url)).json()

	async def set_chat_tipping(self, chatId: str, enabled: bool = True) -> resp.Chat:
		"""
		Allow or forbid coin tips in a chat (host or co-host).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		- enabled : True to allow them.
		"""
		mode = "enable" if enabled else "disable"
		return resp.Chat((await (await self.req.make_async_request("POST", f"/g/s/chat/thread/{chatId}/tipping-perm-status/{mode}")).json()).get("thread") or {})

	async def claim_chat_host(self, chatId: str) -> resp.Chat:
		"""
		Become the host of a chat whose host is gone (a co-host first, else the oldest member).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		"""
		return resp.Chat((await (await self.req.make_async_request("POST", f"/g/s/chat/thread/{chatId}/transfer-organizer/apply")).json()).get("thread") or {})

	async def ring_to_call(self, chatId: str, userId: str) -> dict[str, Any]:
		"""
		Call a member of the chat into the call going on.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		- userId : ID of the member.
		"""
		return await (await self.req.make_async_request("POST", f"/g/s/chat/thread/{chatId}/member/{userId}/invite-av-chat")).json()

	async def can_invite_to_chat(self, userId: str) -> bool:
		"""
		Whether someone can be invited to a chat (no blocks and invitations open).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- userId : ID of the user.
		"""
		try:
			await self.req.make_async_request("GET", f"/g/s/user-profile/{self.userId}/chat-invite-check/{userId}")
		except (exceptions.ActionNotAllowed, exceptions.AccountDoesntExist):
			return False
		return True

	async def get_view_once_state(self, viewOnceId: str) -> dict[str, Any]:
		"""
		The state of a view-once message: ``opened``, ``expired``, ``video``, ``viewCount``
		(to its sender)...

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- viewOnceId : ID of the view-once message.
		"""
		return await (await self.req.make_async_request("GET", f"/g/s/chat/view-once/{viewOnceId}")).json()

	async def get_chat_category(self, categoryId: str, language: str = "en", start: int = 0, size: int = 20) -> dict[str, Any]:
		"""
		The public chats of a category of the explore screen.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- categoryId : ID of the category.
		- language : Language of the chats.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return await (await self.req.make_async_request("GET", f"/g/s/chat/thread/explore/categories/{categoryId}?language={language}&start={start}&size={size}")).json()

	async def thank_chat_tipper(self, chatId: str, userId: str) -> dict[str, Any]:
		"""
		Thank someone who gave coins to a global chat (host only; marks ``lastThankedTime``).

		Not tested live: dynamic route of the server, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		- userId : ID of the user who tipped.
		"""
		return await (await self.req.make_async_request("POST", f"/g/s/chat/thread/{chatId}/tipping/tipped-users/{userId}/thank")).json()

	async def roll_dice(self, chatId: str, sides: int = 6, language: str | None = None) -> resp.Message:
		"""
		Ask the AltAmino server to roll a die in a global chat (``/d{sides}``, 1 to 1,000,000,000).

		Not tested live: server-generated dice command, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		- sides : Number of sides (default 6).
		- language : ``"es"``, ``"en"``, ``"pt"`` or ``"fr"`` (optional).
		"""
		return await self.send_message(chatId, f"/d{sides}", diceLanguage=language)

	async def flip_coin(self, chatId: str, language: str | None = None) -> resp.Message:
		"""
		Ask the AltAmino server to flip a coin in a global chat (``/coin``).

		Not tested live: server-generated coin command, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		- language : ``"es"``, ``"en"``, ``"pt"`` or ``"fr"`` (optional).
		"""
		return await self.send_message(chatId, "/coin", diceLanguage=language)
