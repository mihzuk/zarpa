#GENERADO por herramientas/sincrono.py desde zarpa/api/_async/sub/altacm.py: no lo edites a mano;
#cambia el asíncrono y vuelve a generar.
from __future__ import annotations
from zarpa.api.base import SyncBaseClass
from zarpa.objects import args, resp


class AltACMModule(SyncBaseClass):
	comId: str | int | None
	

	def unpromote_user(self, userId: str) -> dict:
		return (self.req.make_request("DELETE",  f"/altacm/s/community/x{self.comId}/user/{userId}/promote")).json()


	def promote_user(self, userId: str, role: int) -> dict:
		data = {
			"role": role,
		}
		return (self.req.make_request("POST",  f"/altacm/s/community/x{self.comId}/user/{userId}/promote", data)).json()





	def create_community(self, name, aminoId, agentGlobalLink, lang) -> dict:

		data = {
			"name": name,
			"aminoId": aminoId,
			"agentGlobalLink": agentGlobalLink,
			"lang": lang
		}
		
		return (self.req.make_request("POST",  f"/altacm/s/community/create", data)).json()


	def delete_community(self) -> dict:

		return (self.req.make_request("DELETE",  f"/altacm/s/community/x{self.comId}/destroy")).json()



	def edit_community(
		self,
		name: str | None = None,
		tagline: str | None = None,
		aminoId: str | None = None,
		description: str | None = None,
		guidelines: str | None = None,
		icon: str | None = None,
		coverUrl: str | None = None,
		themeUrl: str | None = None,
		themeColor: str | None = None,
		themeRevision: int | None = None,
	) -> dict:
		data = {
			k: v for k, v in {
				"name": name,
				"tagline": tagline,
				"aminoId": aminoId,
				"description": description,
				"guidelines": guidelines,
				"icon": icon,
				"coverUrl": coverUrl,
				"themeUrl": themeUrl,
				"themeColor": themeColor,
				"themeRevision": themeRevision,
			}.items() if v is not None
		}
		return (self.req.make_request(
			"POST",
			f"/altacm/s/community/x{self.comId}/edit",
			data
		)).json()