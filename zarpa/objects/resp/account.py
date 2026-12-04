from typing import Optional, Dict, Any
from .base_object import BaseObject


class Account(BaseObject):
    #los nombres de antes (avisan y se quitan en la 2.0)
    _ALIAS = {
        "advanced_settings": "advancedSettings",
        "aminoId_editable": "aminoIdEditable",
        "apple_id": "appleID",
        "created_time": "createdTime",
        "email_activation": "emailActivation",
        "facebook_id": "facebookID",
        "google_id": "googleID",
        "media_list": "mediaList",
        "modified_time": "modifiedTime",
        "phone_number": "phoneNumber",
        "phone_number_activation": "phoneNumberActivation",
        "security_level": "securityLevel",
        "twitter_id": "twitterID",
    }

    def __init__(self, data: Dict[str, Any]):
        super().__init__(data)
        data = data.get("account", {})
        self.data = data

        self.username: str = data.get("username", "")
        self.status: int = data.get("status", 0)
        self.userId: str = data.get("uid", "")
        self.modifiedTime: str = data.get("modifiedTime", "")
        self.twitterID: str = data.get("twitterID", "")
        self.activation: int = data.get("activation", 0)
        self.phoneNumberActivation: int = data.get("phoneNumberActivation", 0)
        self.emailActivation: int = data.get("emailActivation", 0)
        self.appleID: str = data.get("appleID", "")
        self.facebookID: str = data.get("facebookID", "")
        self.nickname: str = data.get("nickname", "")
        self.mediaList: str = data.get("mediaList", "")
        self.googleID: str = data.get("googleID", "")
        self.icon: str = data.get("icon", "")
        self.securityLevel: int = data.get("securityLevel", 0)
        self.phoneNumber: str = data.get("phoneNumber", "")
        self.membership: str = data.get("membership", "")
        self.advancedSettings: dict[str, Any] = data.get("advancedSettings", {})
        self.role: int = data.get("role", 0)
        self.aminoIdEditable: bool = data.get("aminoIdEditable", False)
        self.aminoId: str = data.get("aminoId", "")
        self.createdTime: str = data.get("createdTime", "")
        self.extensions: dict[str, Any] = data.get("extensions", {})
        self.email: str = data.get("email", "")
