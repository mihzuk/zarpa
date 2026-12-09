"""zarpa para Anarchy: la API de bots de Anarchy (https://api.anarchyapps.org/developers/bots).

Es otra plataforma y otra API que la de AltAmino: un bot de Anarchy es una cuenta especial (con la
insignia BOT) que recibe eventos de los chats públicos donde lo agregaron y responde con mensajes,
botones, fotos y embeds. Ver docs/anarchy.md.
"""
from __future__ import annotations

from zarpa.anarchy.bot import API, AnarchyBot, image_type
from zarpa.anarchy.errors import AnarchyError
from zarpa.anarchy.objects import (
	AGENT, CURATOR, LEADER, STAFF_ROLES, Author, BotInfo, Button, Command, Embed, EmbedField, Event, LiveGrant,
	LiveRoom, Me, Message, Thread, User,
)
from zarpa.anarchy.webhook import sign_webhook, verify_webhook

__all__ = [
	"AGENT", "API", "AnarchyBot", "AnarchyError", "Author", "BotInfo", "Button", "CURATOR", "Command", "Embed",
	"EmbedField", "Event", "LEADER", "LiveGrant", "LiveRoom", "Me", "Message", "STAFF_ROLES", "Thread", "User",
	"image_type", "sign_webhook", "verify_webhook",
]
