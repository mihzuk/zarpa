#GENERADO por herramientas/sincrono.py desde zarpa/api/_async/altteam.py: no lo edites a mano;
#cambia el asíncrono y vuelve a generar.
from __future__ import annotations
from typing import Any
from zarpa.api.base import SyncBaseClass
from zarpa.objects import args, resp


class AltTeamModule(SyncBaseClass):

    def reset_password_by_support(self, email: str) -> dict[str, Any]:
        """
        Reset password by support.

		Not tested live: it sends a new password to the email of the account.

        **Parameters**
        - email : Email of the account for sending new password.
        """
        
        result = self.req.make_request("POST", "/g/s/altteam/reset-password", {
            "email": email,
        })

        return result.json()

    def link_telegram(self, telegramId: int, aminoId: str | None = None) -> dict[str, Any]:
        """
        Link Telegram ID to AltAmino account.

		Not tested live: it needs a Telegram account and the Telegram bot of AltAmino.
        """
        payload: dict[str, Any] = {"telegramId": telegramId}
        if aminoId:
            payload["aminoId"] = aminoId

        result = self.req.make_request("POST", "/g/s/altteam/telegram/link", payload)
        return result.json()

    def unlink_telegram(self, aminoId: str | None = None) -> dict[str, Any]:
        """
        Unlink Telegram ID from AltAmino account.

		Not tested live: it needs a Telegram account and the Telegram bot of AltAmino.
        """
        payload = {}
        if aminoId:
            payload["aminoId"] = aminoId

        result = self.req.make_request("POST", "/g/s/altteam/telegram/unlink", payload)
        return result.json()