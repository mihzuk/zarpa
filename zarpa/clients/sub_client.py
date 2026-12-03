from __future__ import annotations
from typing import TYPE_CHECKING

from typing import IO

from zarpa.utils.requester import Requester
from zarpa import respObject
from zarpa.api._sync.sub import *

if TYPE_CHECKING:
	from zarpa.clients.client import Client



class SubClient(CommunityChatsModule):
	comId: str | int | None = None

	def __init__(self, client: Client, comId: str | int | None = None, aminoId: str | None = None):
		self.req: Requester = client.req

		if comId: self.comId = comId
		elif aminoId:
			link = f"http://altamino.top/c/{aminoId}"
			self.comId = client.get_from_link(link).comId
		self._client = client

	def upload_media(self, file: bytes | IO, fileType: str | None = None) -> respObject.MediaObject:
		"""Upload an image or an audio (bytes or a file). See ``Client.upload_media``."""
		return self._client.upload_media(file, fileType)
