from __future__ import annotations
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import args, resp
from zarpa import args
from base64 import b64encode


from typing import Any, BinaryIO
from mimetypes import guess_type
from time import time
from uuid import uuid4
from urllib.parse import quote
from zarpa.utils import exceptions

from zarpa.utils.pagination import Page


class CommunityChatsModule(AsyncBaseClass):
	comId: str | int | None

	async def send_message(self, chatId: str, message: str, replyId: str | None = None, mentionUserIds: list[Any] | None = None,
	                       extensions: dict[str, Any] | None = None, diceLanguage: str | None = None) -> resp.Message:
		"""
		Send a text message to a chat; ``mentionUserIds`` mentions members, ``replyId`` answers a
		message, ``extensions`` adds AltAmino message extensions and ``diceLanguage`` picks the
		language (``"es"``, ``"en"``, ``"pt"`` or ``"fr"``) for server dice commands like
		``/dado`` or ``/coin`` (tested live).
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

		return resp.Message(await (await self.req.make_async_request("POST",  f"/x{self.comId}/s/chat/thread/{chatId}/message", data)).json())



	async def send_sticker(self, chatId: str, stickerId: str) -> resp.Message:
		"""
		Send a sticker to a chat (``stickerId`` of a sticker collection the account has).

		Not tested live: the bot account has no stickers.
		"""
		data = {
		"type": args.MessageTypes.Sticker,
		#"clientRefId": clientrefid(),
		"uid": self.userId,
		"stickerId": stickerId
		}

		return resp.Message(await (await self.req.make_async_request("POST",  f"/x{self.comId}/s/chat/thread/{chatId}/message", data)).json())

	async def send_media(self, chatId: str, file: BinaryIO, fileType: str | None = None, mediaUhqEnabled: bool = False) -> resp.Message:
		"""
		Send an image, a GIF or an audio file (an open file in binary mode) to a chat (tested live).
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
			data["type"] =  args.MessageTypes.Voice
			data["mediaType"] = 110
		elif fileType in [
			args.UploadType.gif,
			args.UploadType.image_jpeg,
			args.UploadType.image_jpg,
			args.UploadType.image_png]:
			data["mediaUhqEnabled"] = mediaUhqEnabled
			data["mediaType"] = 100

		return resp.Message(await (await self.req.make_async_request("POST",  f"/x{self.comId}/s/chat/thread/{chatId}/message", data)).json())







	async def join_chat(self, chatId: str) -> resp.BaseObject:
		"""
		Join an Chat (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		"""
		return resp.BaseObject(await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/member/{self.userId}", headers={"Content-Type": "application/x-www-form-urlencoded"})).json())

	async def leave_chat(self, chatId: str) -> resp.BaseObject:
		"""
		Leave an Chat (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		"""
		return resp.BaseObject(await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/chat/thread/{chatId}/member/{self.userId}", headers={"Content-Type": "application/x-www-form-urlencoded"})).json())



	async def add_co_hosts(self, chatId: str, coHosts: list[Any], comId: str | int | None = None) -> dict[str, Any]:
		"""
		Add assistants to chat (tested live)

		**Parameters**
		- chatId : id of the chat
		- coHosts : user id's
		"""
		data = {
			"uidList": coHosts
		}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/chat/thread/{chatId}/co-host", data)).json()

	async def delete_co_host(self, chatId: str, userId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Remove co-host from chat
		**Parameters**:
		- chatId: id of the chat 
		- userId: id of the user (tested live)
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{comId or self.comId}/s/chat/thread/{chatId}/co-host/{userId}")).json()


	async def transfer_host(self, chatId: str, userIds: list[str], comId: str | int | None = None) -> dict[str, Any]:
		"""
		transfer host from chat

		Not tested live: the other member has to accept it from another account.

		**Parameters**:
		- chatId: id of the chat 
		- userIds: id of the user's
		"""
		data = {"uidList": userIds }
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/chat/thread/{chatId}/transfer-organizer", data)).json()

	async def accept_host(self, chatId: str, requestId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Accepting host in chat.

		Not tested live: it needs a transfer from another account.

		**Parameters**:
		- chatId: id of the chat 
		- requestId: host transfer request ID
		"""
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/chat/thread/{chatId}/transfer-organizer/{requestId}/accept")).json()

	async def kick(self, userId: str, chatId: str, allowRejoin: bool = True, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Remove a member from a chat (host or co-host); with ``allowRejoin=False`` they cannot come back (tested live).
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{comId or self.comId}/s/chat/thread/{chatId}/member/{userId}?allowRejoin={int(allowRejoin)}")).json()


	async def delete_chat(self, chatId: str) -> dict[str, Any]:
		"""
		Delete a Chat (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/chat/thread/{chatId}")).json()



	async def get_my_chats(self, start: int = 0, size: int = 25) -> list[resp.Chat]:
		"""
		List of Chats the account is in (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.

		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread?type=joined-me&start={start}&size={size}")).json())["threadList"]
		return [resp.Chat(x) for x in result]

	async def get_chat_invitations(self, start: int = 0, size: int = 100) -> list[resp.Chat]:
		"""
		The chats of this community the account was invited to and has not joined yet
		(``membershipStatus`` 2). Accept one with ``join_chat(chat.chatId)`` and turn it down with
		``leave_chat(chat.chatId)``. For every community at once, use the global client's
		get_chat_invitations; to know the moment it happens, ``wsEvent.on_chat_invite``.

		Not tested live: it filters get_my_chats, which also lists the invitations.

		**Parameters**
		- start : Where to start the list of chats that is filtered.
		- size : How many chats are looked at (at most 100).
		"""
		return [chat for chat in await self.get_my_chats(start, size) if chat.membershipStatus == 2]


	async def get_chat(self, chatId: str) -> resp.Chat:
		"""
		Get the Chat Object from an Chat ID (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		"""
		return resp.Chat(await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread/{chatId}")).json())

	async def get_chat_users(self, chatId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Getting users in chat (tested live).

		**Parameters**:
		- chatId : ID of the Chat.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread/{chatId}/member?cv=1.2&type=default&start={start}&size={size}")).json())["memberList"]
		return [resp.UserProfile(x) for x in result]

	async def get_chat_messages(self, chatId: str, size: int = 25, pageToken: str | None = None) -> list[resp.Message]:
		"""
		The last messages of a chat, from newest to oldest. Deleted messages show up as
		type 100 without content (the server does not send an event when a message is deleted) (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- size : Size of the list.
		- pageToken : To ask for older messages (see ``get_chat_messages_page``).
		"""
		return (await self.get_chat_messages_page(chatId, size, pageToken)).items

	async def get_chat_messages_page(self, chatId: str, size: int = 25, pageToken: str | None = None) -> Page[resp.Message]:
		"""
		A page of messages of a chat, with the token of the next (older) page. To go through
		the whole history: ``paginate(sub.get_chat_messages_page, chatId, size=100)`` (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- size : Size of the page.
		- pageToken : The ``next_page_token`` of the previous page (None: the newest).
		"""
		url = f"/x{self.comId}/s/chat/thread/{chatId}/message?v=2&pagingType=t&size={size}"
		if pageToken: url += f"&pageToken={quote(pageToken, safe='')}"
		data = await (await self.req.make_async_request("GET", url)).json()
		return Page([resp.Message(x) for x in data.get("messageList") or []], (data.get("paging") or {}).get("nextPageToken"))

	async def send_voice(self, chatId: str, audio: bytes, replyId: str | None = None) -> resp.Message:
		"""
		A voice note, like the ones recorded in the app (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- audio : AAC audio in ADTS (what the app records), as bytes.
		- replyId : ID of the message to reply to.
		"""
		data = {
			"type": args.MessageTypes.Voice,
			"content": None,
			"attachedObject": None,
			"mediaType": 110,
			"mediaUploadValueContentType": args.UploadType.audio,
			"mediaUploadValue": b64encode(audio).decode(),
			"uid": self.userId,
		}
		if replyId: data["replyMessageId"] = replyId
		return resp.Message(await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/message", data)).json())

	async def send_image(self, chatId: str, image: bytes, message: str | None = None, replyId: str | None = None,
	                     mentionUserIds: list[Any] | None = None, contentType: str = "image/jpeg",
	                     spoiler: bool = False, album: dict[str, Any] | None = None,
	                     extensions: dict[str, Any] | None = None) -> resp.Message:
		"""
		An image and a text in the same message (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- image : The image (bytes).
		- message : Text under the image.
		- replyId : ID of the message to reply to.
		- mentionUserIds : IDs of the mentioned users.
		- contentType : "image/jpeg", "image/png" or "image/gif".
		- spoiler : Mark the image as a spoiler (``extensions.altaminoSpoiler``).
		- album : Album metadata (``{"id": uuid, "index": 0..size-1, "size": 2..10}``).
		- extensions : Extra AltAmino message extensions.
		"""
		data: dict[str, Any] = {
			"type": args.MessageTypes.Text,
			"content": message,
			"mediaType": 100,
			"mediaUploadValue": b64encode(image).decode(),
			"mediaUploadValueContentType": contentType,
			"attachedObject": None,
		}
		if replyId: data["replyMessageId"] = replyId
		if mentionUserIds or spoiler or album is not None or extensions:
			ext = dict(extensions or {})
			if mentionUserIds: ext["mentionedArray"] = [{"uid": uid} for uid in mentionUserIds]
			if spoiler: ext["altaminoSpoiler"] = True
			if album is not None: ext["altaminoAlbum"] = album
			data["extensions"] = ext
		return resp.Message(await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/message", data)).json())

	async def delete_message(self, chatId: str, messageId: str, asStaff: bool = False, reason: str | None = None) -> dict[str, Any]:
		"""
		Delete a message. With asStaff, the message of anyone (curator or leader only),
		and the reason stays in the moderation log (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- messageId : ID of the Message.
		- asStaff : Delete it as staff.
		- reason : Reason (only with asStaff).
		"""
		if not asStaff:
			return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/chat/thread/{chatId}/message/{messageId}")).json()
		data = {"adminOpName": 102, "adminOpNote": {"content": reason}, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/message/{messageId}/admin", data)).json()

	async def start_chat(self, userIds: list[str], message: str, chatType: int = 0) -> resp.Chat:
		"""
		Start a chat with someone, with a first message (0: private chat) (tested live).

		**Parameters**
		- userIds : IDs of the invited users.
		- message : The first message.
		- chatType : 0 private, 1 group, 2 public.
		"""
		data = {"type": chatType, "inviteeUids": userIds, "title": None, "content": None,
				"initialMessageContent": message, "timestamp": int(time() * 1000)}
		return resp.Chat((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread", data)).json()).get("thread", {}))

	async def set_view_only(self, chatId: str, enabled: bool = True) -> dict[str, Any]:
		"""
		Turn read-only mode of a chat on or off (only the host and co-hosts can write).
		The account has to be the host or a co-host of the chat: being curator or leader
		is not enough (the server answers ActionNotAllowed) (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- enabled : True to turn it on, False to turn it off.
		"""
		data = {"timestamp": int(time() * 1000)}
		action = "enable" if enabled else "disable"
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/view-only/{action}", data)).json()

	async def invite_to_chat(self, chatId: str, userIds: list[str]) -> dict[str, Any]:
		"""
		Invite users to a chat; they get the invitation like from the app (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- userIds : IDs of the users to invite.
		"""
		data = {"uids": userIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/member/invite", data)).json()

	async def edit_chat(self, chatId: str, title: str | None = None, content: str | None = None, icon: str | None = None,
		announcement: str | None = None, pinAnnouncement: bool | None = None) -> resp.Chat:
		"""
		Change the name, the description, the icon or the announcement of a chat; what is None
		is left as it is (tested live). The account has to be the host or a co-host.

		AltAmino deletes the announcement on every edit that does not send it again, so this
		function reads the chat first and keeps the current announcement.

		**Parameters**
		- chatId : ID of the Chat.
		- title : The new name.
		- content : The new description.
		- icon : Link of the new icon (the ``mediaValue`` that ``upload_media`` gives).
		- announcement : The new announcement ("" to delete it).
		- pinAnnouncement : True to pin the announcement on top of the chat, False to unpin it.
		"""
		data: dict[str, Any] = {"timestamp": int(time() * 1000)}
		if title is not None: data["title"] = title
		if content is not None: data["content"] = content
		if icon is not None: data["icon"] = icon
		if announcement is None or pinAnnouncement is None:
			actual = (await self.get_chat(chatId)).data.get("extensions") or {}
			if announcement is None: announcement = actual.get("announcement")
			if pinAnnouncement is None: pinAnnouncement = bool(actual.get("pinAnnouncement"))
		data["extensions"] = {"announcement": announcement or None, "pinAnnouncement": pinAnnouncement}
		return resp.Chat((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}", data)).json()).get("thread", {}))

	async def set_chat_background(self, chatId: str, image: str) -> resp.Chat:
		"""
		Change the background of a chat (tested live). The account has to be the host or a co-host.

		**Parameters**
		- chatId : ID of the Chat.
		- image : Link of the image (the ``mediaValue`` that ``upload_media`` gives).
		"""
		data = {"media": [100, image, None], "timestamp": int(time() * 1000)}
		return resp.Chat((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/member/{self.userId}/background", data)).json()).get("thread", {}))

	async def apply_chat_bubble(self, chatId: str, bubbleId: str) -> dict[str, Any]:
		"""
		Use one of the account's chat bubbles in a chat (tested live). The bubbles are in
		``get_chat_bubbles``.

		**Parameters**
		- chatId : ID of the Chat.
		- bubbleId : ID of the bubble.
		"""
		data = {"bubbleId": bubbleId, "applyToAll": 0, "threadId": chatId, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/apply-bubble", data)).json()

	async def get_public_chats(self, start: int = 0, size: int = 25) -> list[resp.Chat]:
		"""
		The public chats of the community, also the ones the account is not in (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread?type=public-all&filterType=recommended&start={start}&size={size}")).json()).get("threadList") or []
		return [resp.Chat(x) for x in result]

	async def get_featured_live_chats(self, size: int = 5) -> list[resp.Chat]:
		"""
		The chats the staff featured on the top bar of the community (the "speed dial" of the app) (tested live).

		**Parameters**
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/live-layer/speed-dial-public?v=2&size={size}")).json()).get("threadList") or []
		return [resp.Chat(x) for x in result]

	async def get_chat_tips(self, chatId: str) -> dict[str, Any]:
		"""
		The coins given to a chat: ``tipSummary`` and ``globalTipSummary``, each with
		``tippersCount`` and ``totalCoins`` (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread/{chatId}/tipping/tipped-users-summary?start=0&size=25")).json()
		return {k: v for k, v in data.items() if not k.startswith("api:")}

	async def get_chat_reputation(self, chatId: str) -> dict[str, Any]:
		"""
		The reputation earned in the voice chats of a chat: ``totalReputation``,
		``participantCount`` and ``duration`` (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread/{chatId}/avchat-reputation")).json()
		return {k: v for k, v in data.items() if not k.startswith("api:")}

	async def get_message(self, chatId: str, messageId: str) -> resp.Message:
		"""
		A message of a chat by its ID (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- messageId : ID of the message.
		"""
		return resp.Message(await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread/{chatId}/message/{messageId}")).json())

	async def edit_message(self, chatId: str, messageId: str, content: str) -> resp.Message:
		"""
		Change the text of a message the account sent; it shows as edited (tested live).
		Only text messages, and at most 5 edits per second.

		**Parameters**
		- chatId : ID of the Chat.
		- messageId : ID of the message.
		- content : The new text.
		"""
		data = {"content": content, "timestamp": int(time() * 1000)}
		return resp.Message(await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/message/{messageId}", data)).json())

	async def mark_as_read(self, chatId: str, messageId: str, createdTime: str) -> dict[str, Any]:
		"""
		Mark a chat as read up to a message (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- messageId : ID of the last message read.
		- createdTime : ``createdTime`` of that message.
		"""
		data = {"messageId": messageId, "createdTime": createdTime, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/mark-as-read", data)).json()

	async def get_reactions(self, chatId: str, messageId: str) -> list[resp.Reaction]:
		"""
		The reactions of a message: each one with ``key``, ``kind``, ``value``, ``count`` and
		``selected`` (whether the account put it) (tested live).

		The AltAmino app does not show reactions yet: they exist in the server, and bots can
		use them already.

		**Parameters**
		- chatId : ID of the Chat.
		- messageId : ID of the message.
		"""
		return [resp.Reaction(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread/{chatId}/message/{messageId}/reaction")).json()).get("reactionList") or []]

	async def add_reaction(self, chatId: str, messageId: str, value: str, kind: str = "emoji", replace: bool = False) -> list[resp.Reaction]:
		"""
		React to a message with an emoji or a sticker; returns the reactions of the message
		(tested live). Up to 3 different reactions per person and message, and 20 per minute.

		**Parameters**
		- chatId : ID of the Chat.
		- messageId : ID of the message.
		- value : The emoji (for example "😺"), or the ``stickerId``.
		- kind : "emoji" or "sticker".
		- replace : True to remove the account's other reactions to that message.
		"""
		data = {"kind": kind, "value": value}
		metodo = "PUT" if replace else "POST"
		return [resp.Reaction(x) for x in (await (await self.req.make_async_request(metodo, f"/x{self.comId}/s/chat/thread/{chatId}/message/{messageId}/reaction", data)).json()).get("reactionList") or []]

	async def remove_reaction(self, chatId: str, messageId: str, value: str, kind: str = "emoji") -> list[resp.Reaction]:
		"""
		Remove a reaction the account put on a message (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- messageId : ID of the message.
		- value : The emoji, or the ``stickerId``.
		- kind : "emoji" or "sticker".
		"""
		key = quote(f"{kind}:{value}", safe="")
		return [resp.Reaction(x) for x in (await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/chat/thread/{chatId}/message/{messageId}/reaction/{key}")).json()).get("reactionList") or []]

	async def mute_chat(self, chatId: str, muted: bool = True) -> dict[str, Any]:
		"""
		Silence the notifications of a chat for the account, or turn them back on (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- muted : True to silence it, False to hear it again.
		"""
		data = {"alertOption": 2 if muted else 1, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/member/{self.userId}/alert", data)).json()

	async def pin_chat(self, chatId: str, pinned: bool = True) -> dict[str, Any]:
		"""
		Pin a chat on top of the account's chat list, or unpin it (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- pinned : True to pin it, False to unpin it.
		"""
		action = "pin" if pinned else "unpin"
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/{action}", {"timestamp": int(time() * 1000)})).json()

	async def set_members_can_invite(self, chatId: str, enabled: bool = True) -> dict[str, Any]:
		"""
		Let the members of a chat invite others, or not (tested live). The account has to be
		the host or a co-host.

		**Parameters**
		- chatId : ID of the Chat.
		- enabled : True to let them, False to forbid it.
		"""
		action = "enable" if enabled else "disable"
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/members-can-invite/{action}", {"timestamp": int(time() * 1000)})).json()

	async def get_co_hosts(self, chatId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		The co-hosts of a chat (tested live). Only the host of the chat can see them.

		**Parameters**
		- chatId : ID of the Chat.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread/{chatId}/co-host?start={start}&size={size}")).json()
		return [resp.UserProfile(x) for x in data.get("userProfileList") or []]

	async def tip_chat(self, chatId: str, coins: int) -> dict[str, Any]:
		"""
		Give coins to a chat; they go to its host and leave the wallet of the account
		(tested live). Between 1 and 500 coins.

		**Parameters**
		- chatId : ID of the Chat.
		- coins : How many coins.
		"""
		data = {"coins": coins, "tippingContext": {"transactionId": str(uuid4())}, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/tipping", data)).json()

	async def get_chat_tippers(self, chatId: str, start: int = 0, size: int = 25) -> list[resp.Tipper]:
		"""
		Who gave coins to a chat (tested live).

		**Parameters**
		- chatId : ID of the Chat.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Tipper(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread/{chatId}/tipping/tipped-users?start={start}&size={size}")).json()).get("tippedUserList") or []]

	async def search_my_chats(self, query: str, start: int = 0, size: int = 25) -> list[resp.Chat]:
		"""
		Search the account's chats by title (tested live).

		**Parameters**
		- query : What to look for in the title.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/chat/thread/search?q={quote(query, safe='')}&start={start}&size={size}"
		return [resp.Chat(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("threadList") or []]

	async def search_public_chats(self, query: str, size: int = 25) -> list[resp.Chat]:
		"""
		Search the public chats of the community by title, also the ones the account is not
		in (tested live).

		**Parameters**
		- query : What to look for in the title.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/chat/thread/explore/search?q={quote(query, safe='')}&size={size}"
		data = await (await self.req.make_async_request("GET", url)).json()
		return [resp.Chat(x) for x in (data.get("threadListWrapper") or {}).get("threadList") or []]

	async def get_active_public_chats(self, start: int = 0, size: int = 20) -> list[resp.Chat]:
		"""
		The public chats where people are chatting right now (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/live-layer/public-chats?start={start}&size={size}")).json()
		return [resp.Chat(x) for x in data.get("threadList") or []]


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
		url = f"/x{self.comId}/s/chat/thread/{chatId}/message/{messageId}/reaction-users?start={start}&size={size}"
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
		return resp.Chat((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/tipping-perm-status/{mode}")).json()).get("thread") or {})

	async def claim_chat_host(self, chatId: str) -> resp.Chat:
		"""
		Become the host of a chat whose host is gone (a co-host first, else the oldest member).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		"""
		return resp.Chat((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/transfer-organizer/apply")).json()).get("thread") or {})

	async def ring_to_call(self, chatId: str, userId: str) -> dict[str, Any]:
		"""
		Call a member of the chat into the call going on.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		- userId : ID of the member.
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/member/{userId}/invite-av-chat")).json()

	async def can_invite_to_chat(self, userId: str) -> bool:
		"""
		Whether someone can be invited to a chat (no blocks and invitations open).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- userId : ID of the user.
		"""
		try:
			await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile/{self.userId}/chat-invite-check/{userId}")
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
		return await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/view-once/{viewOnceId}")).json()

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
		return await (await self.req.make_async_request("GET", f"/x{self.comId}/s/chat/thread/explore/categories/{categoryId}?language={language}&start={start}&size={size}")).json()

	async def thank_chat_tipper(self, chatId: str, userId: str) -> dict[str, Any]:
		"""
		Thank someone who gave coins to a chat (host only; marks ``lastThankedTime``).

		Not tested live: dynamic route of the server, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		- userId : ID of the user who tipped.
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/chat/thread/{chatId}/tipping/tipped-users/{userId}/thank")).json()

	async def roll_dice(self, chatId: str, sides: int = 6, language: str | None = None) -> resp.Message:
		"""
		Ask the AltAmino server to roll a die in a chat (``/d{sides}``, 1 to 1,000,000,000).

		Not tested live: server-generated dice command, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		- sides : Number of sides (default 6).
		- language : ``"es"``, ``"en"``, ``"pt"`` or ``"fr"`` (optional).
		"""
		return await self.send_message(chatId, f"/d{sides}", diceLanguage=language)

	async def flip_coin(self, chatId: str, language: str | None = None) -> resp.Message:
		"""
		Ask the AltAmino server to flip a coin in a chat (``/coin``).

		Not tested live: server-generated coin command, checked against its source.

		**Parameters**
		- chatId : ID of the chat.
		- language : ``"es"``, ``"en"``, ``"pt"`` or ``"fr"`` (optional).
		"""
		return await self.send_message(chatId, "/coin", diceLanguage=language)
