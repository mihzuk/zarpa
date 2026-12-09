from __future__ import annotations

from zarpa.api.base import AsyncBaseClass
from zarpa.utils.generators import Generator

from zarpa import args, respObject
from zarpa.utils import exceptions, log


class AuthModule(AsyncBaseClass):


	async def login(self, email: str, password: str | None = None, secret: str | None = None, clientType: int = args.ClientTypes.User) -> respObject.AuthData:
		"""
		Login into an account (tested live).

		**Parameters**
		- email : Email of the account.
		- password : Password of the account.
		- secret : secret of the account
		- clientType: Type of Client.
		"""
		if password is None and secret is None: raise exceptions.SpecifyType("Either password or secret must be provided.")
		result = await self.req.make_async_request("POST", "/g/s/auth/login", {
			"email": email,
			"v": 2,
			"secret": secret if secret else f"0 {password}",
			"deviceID": self.deviceId,
			"clientType": clientType,
			"action": "normal",
		})

		data = await result.json()
		self.me = respObject.AuthData(data)

		self.set_sid(self.me.sid)
		self.set_userId(self.me.auid)
		#para volver a entrar solo cuando caduque la sesión (ver _renew_session)
		self._login_data = (email, password, secret, clientType)
		await self.ws_connect()
		return self.me

	async def _renew_session(self) -> bool:
		"""
		Log in again with the data of the last ``login`` and reconnect the socket with the new
		session. zarpa calls it by itself when AltAmino says the session expired (it lasts a day),
		and then repeats the request; turn it off with ``renew_session=False`` in the client.
		"""
		if self._login_data is None:
			return False
		email, password, secret, clientType = self._login_data
		log.warning("[auth] the session expired: logging in again")
		await self.login(email, password, secret, clientType)
		await self.reconnect()
		return True

	async def get_account_info(self) -> respObject.UserProfile:
		"""
		Getting account info about you (tested live).
		"""
		return respObject.UserProfile(await (await self.req.make_async_request("GET", "/g/s/account")).json())


	async def login_sid(self, sid: str, userId: str) -> respObject.AuthData:
		"""
		Login with the session of a previous ``login`` (it lasts a day), without the password (tested live).

		AltAmino only accepts a sid together with the ID of its account (the ``AUID`` header), and
		its sids are random tokens with nothing inside, so both are needed: save ``client.sid`` and
		``client.userId`` after ``login``. Raises ``InvalidSession`` if they do not match or the
		session has expired.

		**Parameters**
		- sid : the ``sid`` of the session.
		- userId : the ID of its account.
		"""
		self.set_sid(sid)
		self.set_userId(userId)
		try:
			cuenta = await (await self.req.make_async_request("GET", "/g/s/account")).json()
		except Exception:
			self.set_sid(None)
			self.set_userId(None)
			raise
		await self.ws_connect()
		self.me = respObject.AuthData({"auid": self.userId, "sid": self.sid, "userProfile": cuenta.get("userProfile") or {}})
		return self.me


	async def logout(self, clientType: int = args.ClientTypes.User) -> respObject.BaseObject:
		"""
		Logout from an account (tested live).
		"""
		result = await (await self.req.make_async_request("POST", "/g/s/auth/logout", {
			"deviceID": self.deviceId,
			"clientType": clientType,
		})).json()
		self.set_sid(None)
		self.set_userId(None)
		self._login_data = None
		self.me = respObject.AuthData({})
		await self.ws_disconnect()
		return respObject.BaseObject(result)
