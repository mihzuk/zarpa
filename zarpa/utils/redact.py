"""Tachar los secretos antes de escribir algo en el registro.

En DEBUG zarpa escribe cada petición (cabeceras, cuerpo y proxy). Ahí van el SID de la sesión, la
contraseña al iniciar sesión y el usuario y la contraseña del proxy: nada de eso debe acabar en un
archivo de registro, en la consola de un servidor o pegado en una issue.
"""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit, urlunsplit

OCULTO = "***"

#cabeceras con la sesión o con credenciales (en minúsculas)
SECRET_HEADERS = frozenset({"ndcauth", "authorization", "proxy-authorization", "cookie"})
#campos del cuerpo con contraseñas, sesiones o códigos de verificación
SECRET_FIELDS = frozenset({
	"secret", "password", "updateSecret", "sid", "validationContext", "code", "token",
	"channelKey", "refreshToken",
})


def redact_headers(headers: dict[str, Any] | None) -> dict[str, Any]:
	"""A copy of the headers with the session and the credentials hidden."""
	copia: dict[str, Any] = {}
	for clave, valor in (headers or {}).items():
		if clave.lower() in SECRET_HEADERS:
			#se deja ver si había sesión, no cuál
			copia[clave] = "sid=" + OCULTO if clave.lower() == "ndcauth" else OCULTO
		else:
			copia[clave] = valor
	return copia


def redact_body(body: Any) -> Any:
	"""A copy of a request body with the passwords, sessions and codes hidden; bytes become their size."""
	if isinstance(body, (bytes, bytearray)):
		return f"<{len(body)} bytes>"
	if isinstance(body, dict):
		return {k: (OCULTO if k in SECRET_FIELDS and v else redact_body(v)) for k, v in body.items()}
	if isinstance(body, list):
		return [redact_body(x) for x in body]
	return body


def redact_url(url: str | None) -> str:
	"""A URL (of a proxy, for example) with the user and the password hidden."""
	if not url:
		return "No proxy"
	partes = urlsplit(url)
	if partes.username is None and partes.password is None:
		return url
	host = partes.hostname or ""
	if partes.port:
		host = f"{host}:{partes.port}"
	return urlunsplit((partes.scheme, f"{OCULTO}@{host}", partes.path, partes.query, partes.fragment))
