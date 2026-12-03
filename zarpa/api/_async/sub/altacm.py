from __future__ import annotations
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import args, resp


class AltACMModule(AsyncBaseClass):
	comId: str | int | None
	

	async def unpromote_user(self, userId: str) -> dict:
		return await (await self.req.make_async_request("DELETE",  f"/altacm/s/community/x{self.comId}/user/{userId}/promote")).json()


	async def promote_user(self, userId: str, role: int) -> dict:
		data = {
			"role": role,
		}
		return await (await self.req.make_async_request("POST",  f"/altacm/s/community/x{self.comId}/user/{userId}/promote", data)).json()





	async def create_community(self, name, aminoId, agentGlobalLink, lang) -> dict:

		data = {
			"name": name,
			"aminoId": aminoId,
			"agentGlobalLink": agentGlobalLink,
			"lang": lang
		}
		
		return await (await self.req.make_async_request("POST",  f"/altacm/s/community/create", data)).json()


	async def delete_community(self) -> dict:

		return await (await self.req.make_async_request("DELETE",  f"/altacm/s/community/x{self.comId}/destroy")).json()



	async def edit_community(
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
		return await (await self.req.make_async_request(
			"POST",
			f"/altacm/s/community/x{self.comId}/edit",
			data
		)).json()