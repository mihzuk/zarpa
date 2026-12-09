from __future__ import annotations

from zarpa.ws.socket import Socket
from zarpa.utils.requester import Requester
from zarpa.objects.args import ProxyConfig, ProxyPool
from zarpa.utils.generators import Generator
from zarpa.utils.state import ThreadSafeState
from zarpa.utils import log
from zarpa.clients.sub_client import SubClient
from zarpa.utils import exceptions

from zarpa import args, respObject

from zarpa.api._sync import *


from typing import Any, IO
from _io import BufferedReader
from zarpa.utils.media import read_media

class Client(
	Socket,
	AuthModule,
	GlobalChatsModule,
	AltTeamModule,
	GlobalCommunitiesModule,
	GlobalUsersModule
	):

	state: ThreadSafeState
	is_async = False

	@property
	def proxy(self) -> ProxyConfig | ProxyPool | None:
		return self.req.proxy

	@proxy.setter
	def proxy(self, proxy: ProxyConfig | ProxyPool | None) -> None:
		self.req.proxy = proxy


	def set_proxy(self, proxy: ProxyConfig | ProxyPool | None) -> None:
		self.req.proxy = proxy

	def __init__(self,
			  deviceId: str | None = None,
			  user_agent: str = "Apple iPhone16,1 iOS v15.0 Main/3.22.0",
			  accept_language: str = "en-us",
			  community_language: str = "en",
			  socket_enable: bool = True,
			  socket_error_trace: bool = False,
			  socket_daemon: bool = True,
			  proxy: ProxyConfig | ProxyPool | None = None,
			  renew_session: bool = True
			  ):


		Socket.__init__(self, socket_error_trace, socket_daemon)
		self.socket_enable = socket_enable

		if deviceId is None:
			deviceId=Generator.gen_deviceId()
			log.warning(f"You didn't explicitly specify a device ID in the client.\nA new device ID was generated for you: {deviceId}.\nSave it for future use.")

		self.req = Requester(user_agent, deviceId, community_language, accept_language, proxy)
		#si la sesión caduca, se vuelve a entrar solo y se repite la petición (ver AuthModule._renew_session)
		if renew_session: self.req.session_renewer = self._renew_session
		self.state = ThreadSafeState()


	def close(self) -> None:
		"""
		Close the socket and the HTTP connection. Call it when the bot stops: ``client.close()``.
		"""
		self.socket_enable = False
		self.ws_disconnect()
		self.req.close()

	def get_community_client(self, comId: str | int | None = None, aminoId: str | None = None) -> SubClient:
		return SubClient(self, comId, aminoId)

	def get_global_client(self) -> SubClient:
		"""
		A client with every function of the community client, but on the global scope of AltAmino
		(the chats and posts outside any community): ``client.get_global_client().get_chat_messages(chatId)``.
		The functions that only exist in a community (staff, check-in, leaderboards...) answer with an error.
		"""
		return SubClient(self, 0)


	def get_from_id(self, objectId: str, objectType: int, comId: int | None = None) -> respObject.FromCode:
		"""
		Get the Object Information from the Object ID and Type.

		**Parameters**
		- objectID : ID of the Object. User ID, Blog ID, etc.
		- objectType : Type of the Object.
		- comId : ID of the Community. Use if the Object is in a Community.
		"""
		data = {
			"objectId": objectId,
			"targetCode": 1,
			"objectType": objectType,
		}

		return respObject.FromCode(self.req.make_request("POST", f"/g/{f's-x{comId}' if comId else 's'}/link-resolution", data).json())

	def get_from_link(self, link: str) -> respObject.FromCode:
		"""
		Get the Object Information from the Amino URL.

		**Parameters**
		- link : link from the Amino.
			- ``http://aminoapps.com/p/EXAMPLE``, the ``link`` is 'EXAMPLE'.
		"""
		return respObject.FromCode(self.req.make_request("GET", f"/g/s/link-resolution?q={link}").json())



	def upload_media(self, file: bytes | IO[Any] | BufferedReader, fileType: str | None = None) -> respObject.MediaObject:
		"""
		Upload an image or an audio to the AltAmino servers. The link is in ``mediaValue``.

		**Parameters**
		- file : The bytes, or a file opened in binary mode.
		- fileType : image/jpeg, image/png, image/gif, audio/aac. Required with bytes; with a file, guessed from its name.
		"""
		content, fileType = read_media(file, fileType)
		return respObject.MediaObject(self.req.make_request("POST", "/g/s/media/upload", content, headers={"Content-Type": fileType}).json())
