from __future__ import annotations
from typing import TYPE_CHECKING

from zarpa.utils.requester import Requester
from zarpa.api._sync.sub import *

if TYPE_CHECKING:
	from zarpa.clients.client import Client



class SubClient(
	CommunityChatsModule, AltACMModule, CommunityAdminModule,
	CommunityBlogsModule, CommunityUsersModule, CommunityModule):
	comId: str | int | None = None

	def __init__(self, client: Client, comId: str | int | None = None, aminoId: str | None = None):
		self.req: Requester = client.req

		if comId: self.comId = comId
		elif aminoId:
			link = f"http://altamino.top/c/{aminoId}"
			self.comId = client.get_from_link(link).comId
