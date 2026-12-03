#GENERADO por herramientas/sincrono.py desde zarpa/api/_async/communities.py: no lo edites a mano;
#cambia el asíncrono y vuelve a generar.
from __future__ import annotations
from zarpa.api.base import SyncBaseClass
from zarpa.objects.resp import Community, BaseObject

from urllib.parse import quote

class GlobalCommunitiesModule(SyncBaseClass):

	def get_joined_communities(self, start: int = 0, size: int = 25) -> list[Community]:
		"""
		List of Communities the account is in.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (self.req.make_request("GET", f"/g/s/community/joined?v=1&start={start}&size={size}")).json()
		return [Community({"community": x}) for x in result.get("communityList", [])]


	def get_community_info(self, comId: int) -> Community:
		"""
		Information of an Community.

		**Parameters**
		- comId : ID of the Community.
		"""
		return Community((self.req.make_request("GET", f"/g/s-x{comId}/community/info?withInfluencerList=1&withTopicList=true&influencerListOrderStrategy=fansCount")).json())



	def join_community(self, comId: int, invitationId: str | None = None) -> BaseObject:
		"""
		Join a Community.

		**Parameters**
		- comId : ID of the Community.
		- invitationId : ID of the Invitation Code.
		"""
		
		data = {"uid": self.userId}
		if invitationId:data["invitationId"] = invitationId
		return BaseObject((self.req.make_request("POST", f"/x{comId}/s/community/join", data)).json())

	def request_join_community(self, comId: int, message: str = "") -> BaseObject:
		"""
		Request to join a Community.

		**Parameters**
		- comId : ID of the Community.
		- message : Message to be sent.
		"""
		return BaseObject((self.req.make_request("POST", f"/x{comId}/s/community/membership-request", {"message": message, "uid": self.userId})).json())

	def leave_community(self, comId: int) -> BaseObject:
		"""
		Leave a Community.

		**Parameters**
		- comId : ID of the Community.
		"""
		return BaseObject((self.req.make_request("POST", f"/x{comId}/s/community/leave")).json())

	def resolve_link(self, link: str) -> dict:
		"""
		What an AltAmino link points to (tested live with https://altamino.top/p/... links):
		``path`` like "x302/blog/ID" and ``extensions.linkInfo`` with ``objectId``,
		``objectType`` and ``ndcId``.

		**Parameters**
		- link : The link.
		"""
		data = (self.req.make_request("GET", f"/g/s/link-resolution?q={quote(link, safe='')}")).json()
		return data.get("linkInfoV2") or {}
