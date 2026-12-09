from __future__ import annotations
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import args, resp
from base64 import b64encode


from typing import Any, BinaryIO
from mimetypes import guess_type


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
	


	async def send_message(self, chatId: str, message: str, replyId: str | None = None, mentionUserIds: list[Any] | None = None) -> resp.Message:
		"""
		Send a text message to a chat; ``mentionUserIds`` mentions members and ``replyId`` answers a message.

		Not tested live: the bot account used for the live tests has no global chats; it is the same request as in a community.
		"""
		message = message.replace("<@", "‎‏").replace("@>", "‬‭")

		data = {
		"type": args.MessageTypes.Text,
		"content": message,
		"attachedObject": None,
		"uid": self.userId
		}

		if replyId:data["replyMessageId"] = replyId
		if mentionUserIds:
			mentions = [{"uid": mention_uid} for mention_uid in mentionUserIds]
			data["extensions"] = {"mentionedArray": mentions}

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


