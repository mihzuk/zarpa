#GENERADO por herramientas/sincrono.py desde zarpa/api/_async/users.py: no lo edites a mano;
#cambia el asíncrono y vuelve a generar.

from __future__ import annotations
from zarpa.api.base import SyncBaseClass
from zarpa.objects import resp



class GlobalUsersModule(SyncBaseClass):



	def follow(self, userId: str):
		"""
		Follow an User or Multiple Users.

		**Parameters**
		- userId : ID of the User or List of IDs of the Users.
		"""
		

		return (self.req.make_request("POST", f"/g/s/user-profile/{userId}/member", headers={"Content-Type": "application/x-www-form-urlencoded"})).json()


	def unfollow(self, userId: str):
		"""
		Unfollow an User.

		**Parameters**
		- userId : ID of the User.
		"""
		return (self.req.make_request("DELETE", f"/g/s/user-profile/{userId}/member/{self.userId}")).json()

	def get_wallet_info(self) -> resp.WalletInfo:
		"""
		The coins of the account (the wallet is global, not per community).
		"""
		return resp.WalletInfo((self.req.make_request("GET", "/g/s/wallet")).json())

	def get_global_user_info(self, userId: str) -> resp.UserProfile:
		"""
		The global profile of a user, the one outside the communities (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return resp.UserProfile(((self.req.make_request("GET", f"/g/s/user-profile/{userId}")).json()).get("userProfile") or {})

	def get_coin_history(self, start: int = 0, size: int = 25) -> list[dict]:
		"""
		The coin movements of the account: ``changedCoins``, ``totalCoins``, ``sourceType``
		and ``createdTime`` (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return ((self.req.make_request("GET", f"/g/s/wallet/coin/history?start={start}&size={size}")).json()).get("coinHistoryList") or []
