from __future__ import annotations
from typing import Any
from zarpa.objects.args.live_types import PlaylistItemTypes, PlaylistStatus
from zarpa import exceptions
from zarpa.utils.generators import WSIdGenerator

class SocketActions:
	_id_gen: WSIdGenerator
	userId: str | None

	async def ws_send(self, req_t: int, **kwargs: Any) -> None: ...
	async def call(self, data: dict[str, Any]) -> None: ...

	async def create_socket_event(self, data: dict[str, Any]) -> None:
		"""
		send data to event handler

		**parameters**
		- data : data to send
		"""
		return await self.call(data)


	async def online(self, comId: int) -> None:
		"""
			this request will show you in the list of online users
			
			**parameters**
			- comId : id of the community
		"""
		data = {
			"actions": ["Browsing"],
			"target":f"ndc://x{comId}/",
			"ndcId":comId,
			"id": self._id_gen.next(),
		}
		await self.ws_send(req_t=304, o=data)


	async def browsing_blogs(self, comId: int, blogId: str | None = None, quizId: str | None = None) -> None:
		"""
			this request will show you in the list of blog viewers
			
			**parameters**
			- comId : id of the community
			- blogId : id of the blog
			- quizId id of the quiz
		"""
		if blogId is None and quizId is None: raise exceptions.SpecifyType
		data = {
			"actions": ["Browsing"],
			"target": f"ndc://x{comId}/blog/{blogId or quizId}",
			"ndcId":comId,
			"params": {
				"blogType": 0 if blogId else 6,
				},
			"id": self._id_gen.next(),
		}
		await self.ws_send(req_t=304, o=data)


	def _chat_action(self, action: str, chatId: str, comId: int | None) -> dict[str, Any]:
		data: dict[str, Any] = {
			"actions": [action],
			"threadId": chatId,
			"target": f"ndc://x{comId or 0}/chat-thread/{chatId}",
			"params": {"threadType": 2},
			"id": self._id_gen.next(),
		}
		if comId: data["ndcId"] = comId
		return data

	async def typing(self, chatId: str, comId: int | None = None) -> None:
		"""
			Show "typing..." in a chat. It stays until a message is sent or ``stop_typing``.

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=304, o=self._chat_action("Typing", chatId, comId))

	async def stop_typing(self, chatId: str, comId: int | None = None) -> None:
		"""
			Stop showing "typing..." in a chat.

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=306, o=self._chat_action("Typing", chatId, comId))

	async def recording(self, chatId: str, comId: int | None = None) -> None:
		"""
			Show "recording audio..." in a chat.

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=304, o=self._chat_action("Recording", chatId, comId))

	async def stop_recording(self, chatId: str, comId: int | None = None) -> None:
		"""
			Stop showing "recording audio..." in a chat.

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=306, o=self._chat_action("Recording", chatId, comId))


	async def join_live_chat(self, chatId: str, comId: int | None = None, as_viewer: bool = False) -> None:
		"""
			join to live chat

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
			- as_viewer : join as a viewer
		"""
		data = {
			"threadId": chatId,
			"joinRole": 2 if as_viewer else 1,
			"id": self._id_gen.next(),
		}
		if comId:data["ndcId"]=int(comId)
		await self.ws_send(req_t=112, o=data)


	async def browsing_leader_boards(self, comId: int) -> None:
		"""
			send a request that will show you in the list of those viewing the leaderboard

			**parameters**
			- comId : id of the community
		"""
		data = {
			"o": {
				"actions": ["Browsing"],
				"target": f"ndc://x{comId}/leaderboards",
				"ndcId": int(comId),
				"params": {"duration": 859},
				"id": self._id_gen.next()
			}
		}
		await self.ws_send(req_t=306, o=data)

	async def start_screening_room(self, chatId: str, comId: int) -> None:
		"""
			start a screening room in a chat and become its presenter
			(the one who controls the playlist with set_screening_playlist)

			How the screening room works (read in the code of the AltAmino app): the presenter's app
			plays the video and sends its picture and sound through Agora (the channel of
			fetch_live_channel), plus its progress every moment; the others only watch that. The
			playlist that zarpa sends is what everyone sees in the list, but the video only reaches
			the others if the presenter streams it through Agora: a bot that only sends the
			playlist leaves the others "loading". Today, besides, AltAmino signs the Agora channel
			with an App ID different from the one of its app, so nobody receives the video of any
			presenter (zarpa#54).

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=112, o={"ndcId": int(comId), "threadId": chatId, "joinRole": 1, "id": self._id_gen.next()})
		await self.ws_send(req_t=108, o={"ndcId": int(comId), "threadId": chatId, "joinRole": 1, "channelType": 5, "id": self._id_gen.next()})


	async def fetch_live_channel(self, chatId: str, comId: int) -> None:
		"""
			ask for the channel of the live room of a chat (the answer arrives as t=201)

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=200, o={"ndcId": int(comId), "threadId": chatId, "id": self._id_gen.next()})


	async def set_screening_playlist(self, chatId: str, comId: int, videos: list[Any], index: int = 0, playing: bool = True) -> None:
		"""
			set the playlist of the screening room (only its presenter can).
			The server answers t=121 and sends the new playlist to the others as t=119.
			See start_screening_room: the others only see the video if the presenter streams it.

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
			- videos : list of (youtubeId, title), or (youtubeId, title, duration in seconds,
			  thumbnail url) with the last two optional, as the app sends them
			- index : the video that is playing
			- playing : False to pause it
		"""
		items = []
		for video in videos:
			videoId, title = video[0], video[1]
			duration = float(video[2]) if len(video) > 2 and video[2] is not None else 0.0
			thumbnail = video[3] if len(video) > 3 else None
			url = f"ytv://{videoId}"
			item: dict[str, Any] = {
				"duration": duration,
				"isDone": False,
				"mediaList": [[103, url, title, None, None, {"fileName": title}]],
				"title": title,
				"type": PlaylistItemTypes.YOUTUBE,
				"url": url,
			}
			if thumbnail:
				item["thumbnailUrl"] = thumbnail
			items.append(item)
		#los valores de la app: 2 suena, 3 en pausa (el 1 es «preparado», no pausa)
		status = PlaylistStatus.PLAYING if playing else PlaylistStatus.PAUSED
		playlist = {"currentItemIndex": index, "currentItemStatus": status, "items": items}
		await self.ws_send(req_t=120, o={"ndcId": int(comId), "threadId": chatId, "playlist": playlist, "id": self._id_gen.next()})


	async def get_screening_playlist(self, chatId: str, comId: int) -> None:
		"""
			ask for the playlist of the screening room (the answer arrives as t=119)

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=122, o={"ndcId": int(comId), "threadId": chatId, "id": self._id_gen.next()})


	async def leave_live_chat(self, chatId: str, comId: int) -> None:
		"""
			leave the live room of a chat

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		#como la app: t=103 deja el canal (y lo cierra si no queda presentador); con joinRole 2 se quedaba de público
		await self.ws_send(req_t=103, o={"ndcId": int(comId), "threadId": chatId, "id": self._id_gen.next()})

	async def open_chat(self, chatId: str, comId: int) -> None:
		"""
			Tell AltAmino the account has a chat open on screen, as the app does: the server answers
			``chat_opened`` (t=101) and ``live_users`` (t=102), and counts it as watching the chat.

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=100, o={"ndcId": int(comId), "threadId": chatId, "id": self._id_gen.next()})


	async def close_chat(self, chatId: str, comId: int) -> None:
		"""
			Tell AltAmino the account closed the chat it had open (``open_chat``); the answer is ``chat_closed`` (t=104).

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=103, o={"ndcId": int(comId), "threadId": chatId, "id": self._id_gen.next()})


	async def get_live_users(self, chatId: str, comId: int) -> None:
		"""
			Ask who is in the live room (voice, video or screening room) of a chat; the answer is
			``live_users`` (t=102) with ``userList`` (``joinRole`` 1 presenter, 2 viewer, and ``userProfile``).

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=105, o={"ndcId": int(comId), "threadId": chatId, "id": self._id_gen.next()})


	async def mark_chat_read(self, chatId: str, comId: int) -> None:
		"""
			Mark a chat as read through the websocket, without a request to the API (there is no answer).

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=1001, o={"ndcId": int(comId), "threadId": chatId, "markHasRead": True, "id": self._id_gen.next()})


	async def request_to_speak(self, chatId: str, comId: int) -> None:
		"""
			Raise the hand in a live room the account is in: it goes to the queue of requests for 15
			minutes. The answer is ``speak_request_sent`` (t=139); the organizers get the queue as
			``speak_requests`` (t=131) and, if they approve it, the account gets ``speak_approved`` (t=130).

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=138, o={"ndcId": int(comId), "threadId": chatId, "id": self._id_gen.next()})


	async def approve_speaker(self, chatId: str, comId: int, userId: str) -> None:
		"""
			Let someone of the queue speak; only the host or the co-hosts of the chat. The answer is
			``speak_request_approved`` (t=135, with ``isOnline``).

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
			- userId : id of the user
		"""
		await self.ws_send(req_t=134, o={"ndcId": int(comId), "threadId": chatId, "uid": userId, "id": self._id_gen.next()})


	async def reject_speaker(self, chatId: str, comId: int, userId: str | None = None) -> None:
		"""
			Take someone out of the queue (only organizers), or, without userId, take back the request
			of the account. The answer is ``speak_request_rejected`` (t=137).

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
			- userId : id of the user
		"""
		await self.ws_send(req_t=136, o={"ndcId": int(comId), "threadId": chatId, "uid": userId or self.userId, "id": self._id_gen.next()})


	async def clear_speak_requests(self, chatId: str, comId: int) -> None:
		"""
			Empty the queue of requests to speak; only the host or the co-hosts. The answer is
			``speak_requests_cleared`` (t=133).

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=132, o={"ndcId": int(comId), "threadId": chatId, "id": self._id_gen.next()})


	async def remove_presenter(self, chatId: str, comId: int, userId: str) -> None:
		"""
			Take the presentation away from someone in a live room (they stay as a viewer); only the
			host or the co-hosts. The answer is ``presenter_removed`` (t=127) and they get
			``my_presentation_removed`` (t=128).

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
			- userId : id of the user
		"""
		await self.ws_send(req_t=126, o={"ndcId": int(comId), "threadId": chatId, "targetUid": userId, "id": self._id_gen.next()})
