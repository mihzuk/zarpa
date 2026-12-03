from __future__ import annotations

from typing import TYPE_CHECKING

from zarpa.utils.requester import Requester
from zarpa.api._async.sub import *

if TYPE_CHECKING:
	from zarpa.clients._async.client import Client


class SubClient(
	CommunityChatsModule, AltACMModule, CommunityAdminModule,
	CommunityBlogsModule, CommunityUsersModule, CommunityModule):
	comId: str | int | None = None

	def __init__(self, client: Client, comId: str | int | None = None, aminoId: str | None = None):
		self.req: Requester = client.req

		if comId: self.comId = comId
		#elif aminoId:
		#	link = f"http://altamino.top/c/{aminoId}"
		#	self.comId = await client.get_from_link(link).comId
		self.upload_media = client.upload_media


