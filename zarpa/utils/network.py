"""Traducir los errores de red de httpx y aiohttp a un error de zarpa que diga qué pasó.

Sin esto, si el DNS no conoce el servidor de AltAmino, el bot se para con un error de httpx o de
aiohttp que no dice qué hacer. ConnectionFailed dice qué servidor falló, por qué y cómo seguir.
"""
from __future__ import annotations

import asyncio
import socket
import ssl
from collections.abc import Iterator
from urllib.parse import urlsplit

import aiohttp
import aiohttp_socks
import httpx

from zarpa.utils.exceptions import ConnectionFailed

#textos de los sistemas cuando el DNS no encuentra un nombre (Linux, macOS, Windows, Android)
_DNS_TEXTS = (
	"getaddrinfo", "name or service not known", "nodename nor servname", "no address associated",
	"temporary failure in name resolution", "name resolution", "[errno 11001]", "[errno 11002]",
	"[errno -2]", "[errno -3]",
)
DIAGNOSE = "Run `python -m zarpa diagnostico` to check the connection step by step."

#los proxys SOCKS (aiohttp-socks) tienen sus propios errores, que no son de aiohttp
_SOCKS_ERRORS: tuple[type[BaseException], ...] = (
	aiohttp_socks.ProxyError, aiohttp_socks.ProxyConnectionError, aiohttp_socks.ProxyTimeoutError,
)
#errores de red de las dos librerías (lo demás no se toca)
NETWORK_ERRORS: tuple[type[BaseException], ...] = (
	httpx.TransportError, aiohttp.ClientConnectionError, asyncio.TimeoutError, TimeoutError,
	socket.gaierror, ssl.SSLError, ConnectionError, *_SOCKS_ERRORS,
)


def _chain(exc: BaseException) -> Iterator[BaseException]:
	"""The error and its causes (__cause__, __context__ and the os_error of aiohttp)."""
	vistos: set[int] = set()
	pendientes: list[BaseException | None] = [exc]
	while pendientes:
		e = pendientes.pop()
		if e is None or id(e) in vistos:
			continue
		vistos.add(id(e))
		yield e
		pendientes.extend([e.__cause__, e.__context__, getattr(e, "os_error", None)])


def reason_of(exc: BaseException) -> str:
	""""dns", "tls", "timeout", "proxy" or "connection"."""
	cadena = list(_chain(exc))
	for e in cadena:
		if isinstance(e, (socket.gaierror, aiohttp.ClientConnectorDNSError)):
			return "dns"
	for e in cadena:
		if any(texto in str(e).lower() for texto in _DNS_TEXTS):
			return "dns"
	for e in cadena:
		if isinstance(e, (ssl.SSLError, aiohttp.ClientSSLError)):
			return "tls"
		if isinstance(e, (httpx.ProxyError, aiohttp.ClientProxyConnectionError, *_SOCKS_ERRORS)):
			return "proxy"
		if isinstance(e, (httpx.TimeoutException, asyncio.TimeoutError, TimeoutError)):
			return "timeout"
	return "connection"


def connection_failed(exc: BaseException, url: str) -> ConnectionFailed:
	"""The ConnectionFailed for a network error while asking ``url``."""
	host = urlsplit(url).hostname or url
	reason = reason_of(exc)
	if reason == "dns":
		texto = (f"Could not resolve {host}: the DNS of this network does not find the AltAmino server. "
		         "Check the internet connection, or use another DNS (1.1.1.1 or 8.8.8.8; on Android, "
		         "Private DNS one.one.one.one). Some networks block the .top domains.")
	elif reason == "tls":
		texto = f"The secure (TLS) connection with {host} failed: check the date and time of the device, or the proxy."
	elif reason == "proxy":
		texto = f"The proxy did not let zarpa reach {host}: check its address, user and password."
	elif reason == "timeout":
		texto = f"{host} took too long to answer: the connection is slow or AltAmino is busy. Try again."
	else:
		texto = f"Could not connect to {host}: check the internet connection."
	return ConnectionFailed(f"{texto} {DIAGNOSE} ({type(exc).__name__}: {exc})", host, reason)
