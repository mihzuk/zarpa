from __future__ import annotations

from zarpa.utils.requester import Requester
from zarpa.utils.generators import Generator
from zarpa import respObject

from typing import Any, IO, TYPE_CHECKING
from _io import BufferedReader


class Base():
	req: Requester
	socket_enable: bool
	me: respObject.AuthData = respObject.AuthData({})
	#los datos del último login (correo, contraseña, secret, tipo), para renovar la sesión
	_login_data: tuple[str, str | None, str | None, int] | None = None

	@property
	def deviceId(self) -> str:
		return self.req.deviceId

	@property
	def userId(self) -> str | None:
		return self.req.userId

	@property
	def sid(self) -> str | None:
		return self.req.sid

	@property
	def user_agent(self) -> str:
		return self.req.user_agent

	@property
	def language(self) -> str:
		return self.req.language


	def set_device(self, deviceId: str) -> None:
		self.req.deviceId = deviceId

	def update_device(self) -> None:
		if self.req.deviceId: self.req.deviceId = Generator.update_deviceId(self.req.deviceId)

	def set_language(self, language: str, region: str = "US") -> None:
		self.req.accept_language = f"{language}-{region}"
		self.req.language = language

	def set_user_agent(self, user_agent: str) -> None:
		self.req.user_agent = user_agent

	def set_userId(self, userId: str | None) -> None:
		self.req.userId = userId

	def set_sid(self, sid: str | None) -> None:
		self.req.sid = sid



class AsyncBaseClass(Base):
	#los pone el cliente (Client): aquí solo se declaran para el tipado
	if TYPE_CHECKING:
		async def ws_disconnect(self) -> None: ...
		async def ws_connect(self) -> None: ...
		async def reconnect(self) -> None: ...


class SyncBaseClass(Base):
	if TYPE_CHECKING:
		def upload_media(self, file: bytes | IO[Any] | BufferedReader, fileType: str | None = None) -> respObject.MediaObject: ...
		def ws_disconnect(self) -> None: ...
		def ws_connect(self) -> None: ...
		def reconnect(self) -> None: ...
