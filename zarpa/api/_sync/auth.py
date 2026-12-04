#GENERADO por herramientas/sincrono.py desde zarpa/api/_async/auth.py: no lo edites a mano;
#cambia el asíncrono y vuelve a generar.
from __future__ import annotations

from zarpa.api.base import SyncBaseClass
from zarpa.utils.generators import Generator

from zarpa import args, respObject
from zarpa.utils import exceptions


class AuthModule(SyncBaseClass):


	def login(self, email: str, password: str | None = None, secret: str | None = None, clientType: int = args.ClientTypes.User) -> respObject.AuthData:
		"""
		Login into an account (tested live).

		**Parameters**
		- email : Email of the account.
		- password : Password of the account.
		- secret : secret of the account
		- clientType: Type of Client.
		"""
		if password is None and secret is None: raise exceptions.SpecifyType("Either password or secret must be provided.")
		result = self.req.make_request("POST", "/g/s/auth/login", {
			"email": email,
			"v": 2,
			"secret": secret if secret else f"0 {password}",
			"deviceID": self.deviceId,
			"clientType": clientType,
			"action": "normal",
		})

		data = result.json()
		self.me = respObject.AuthData(data)

		self.set_sid(self.me.sid)
		self.set_userId(self.me.auid)
		self.ws_connect()
		return self.me

	def get_account_info(self) -> respObject.UserProfile:
		"""
		Getting account info about you (tested live).
		"""
		return respObject.UserProfile((self.req.make_request("GET", "/g/s/account")).json())


	def login_sid(self, sid: str, userId: str) -> respObject.AuthData:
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
			cuenta = (self.req.make_request("GET", "/g/s/account")).json()
		except Exception:
			self.set_sid(None)
			self.set_userId(None)
			raise
		self.ws_connect()
		self.me = respObject.AuthData({"auid": self.userId, "sid": self.sid, "userProfile": cuenta.get("userProfile") or {}})
		return self.me


	def logout(self, clientType: int = args.ClientTypes.User) -> respObject.BaseObject:
		"""
		Logout from an account (tested live).
		"""
		result = (self.req.make_request("POST", "/g/s/auth/logout", {
			"deviceID": self.deviceId,
			"clientType": clientType,
		})).json()
		self.set_sid(None)
		self.set_userId(None)
		self.me = respObject.AuthData({})
		self.ws_disconnect()
		return respObject.BaseObject(result)
