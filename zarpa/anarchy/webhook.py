"""Verificar los eventos que Anarchy manda por webhook.

La firma es HMAC-SHA256 con el secreto del webhook sobre ``<timestamp>.<cuerpo crudo>``, en la cabecera
``X-Anarchy-Bot-Signature: v1=<hex>``; el timestamp va en ``X-Anarchy-Bot-Timestamp`` y no puede tener
más de 5 minutos.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from collections.abc import Mapping

from zarpa.anarchy.objects import Event

SIGNATURE_HEADER = "x-anarchy-bot-signature"
TIMESTAMP_HEADER = "x-anarchy-bot-timestamp"


def sign_webhook(raw_body: bytes | str, secret: str, timestamp: int) -> str:
	"""
	The ``X-Anarchy-Bot-Signature`` value for a body (useful to test your webhook server).

	:param raw_body: The raw body.
	:param secret: The webhook secret.
	:param timestamp: Seconds since the epoch, the same sent in ``X-Anarchy-Bot-Timestamp``.
	"""
	cuerpo = raw_body.encode() if isinstance(raw_body, str) else raw_body
	firma = hmac.new(secret.encode(), str(timestamp).encode() + b"." + cuerpo, hashlib.sha256).hexdigest()
	return f"v1={firma}"


def verify_webhook(raw_body: bytes | str, headers: Mapping[str, str], secret: str, *, tolerance: int = 300, now: float | None = None) -> Event | None:
	"""
	Checks a webhook delivery and returns its event, or ``None`` if it is not valid (answer 401).

	Pass the RAW body, before parsing it. Deduplicate by ``event.event_id``: the same event can arrive more than once.

	:param raw_body: The raw request body.
	:param headers: The request headers (any capitalization).
	:param secret: The webhook secret shown when the bot was created.
	:param tolerance: Maximum age of the signature in seconds (5 minutes).
	:param now: The current time (for tests).
	"""
	cabeceras = {str(nombre).lower(): str(valor) for nombre, valor in headers.items()}
	marca = cabeceras.get(TIMESTAMP_HEADER, "")
	firma = cabeceras.get(SIGNATURE_HEADER, "")
	if not marca.isdigit() or not firma.startswith("v1="):
		return None
	ahora = time.time() if now is None else now
	if abs(ahora - int(marca)) > tolerance:
		return None
	esperada = sign_webhook(raw_body, secret, int(marca))
	#el largo antes de la comparación de tiempo constante
	if len(firma) != len(esperada) or not hmac.compare_digest(firma, esperada):
		return None
	try:
		datos = json.loads(raw_body)
	except (json.JSONDecodeError, UnicodeDecodeError):
		return None
	return Event.from_dict(datos)


__all__ = ["sign_webhook", "verify_webhook"]
