from typing import Any
from . import UserProfile, Account
from .base_object import BaseObject

class AuthData(BaseObject):
    #los nombres de antes (avisan y se quitan en la 2.0)
    _ALIAS = {
        "user_profile": "userProfile",
    }

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)

        self.auid: str | None = data.get("auid")
        self.sid:  str | None= data.get("sid")
        self.userProfile:  UserProfile = UserProfile(data)
        self.account:  Account = Account(data)
