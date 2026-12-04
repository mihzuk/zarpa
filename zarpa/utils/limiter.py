"""Límite de peticiones del lado del cliente, con las reglas del servidor de AltAmino.

El servidor cuenta las peticiones por cuenta y por grupo (publicar, mandar mensajes, propinas...).
Si una cuenta se pasa, no responde «demasiadas peticiones»: pide un captcha (VerificationRequired)
y castiga dos minutos, que vuelven a empezar con cada petición nueva. Reintentar lo empeora, así
que zarpa espera antes de mandar la petición que se pasaría del límite.
"""
from __future__ import annotations

import asyncio
import re
import time
from collections import deque
from dataclasses import dataclass
from threading import Lock

from zarpa.utils import log

_COM = r"/(?:g|x\d+)/s"
_COMUNIDAD = r"/x\d+/s"
_ID = r"[^/]+"


@dataclass(frozen=True)
class Rule:
	"""Una regla: como mucho ``limit`` peticiones del grupo ``tag`` cada ``period`` segundos."""
	tag: str
	methods: frozenset[str]
	pattern: re.Pattern[str]
	limit: int
	period: float


def _regla(tag: str, metodos: str, patron: str, limite: int, periodo: float) -> Rule:
	return Rule(tag, frozenset(metodos.split()), re.compile(f"^{patron}$"), limite, periodo)


#las del servidor (decorador turtlelimiter de altamino/api)
RULES: tuple[Rule, ...] = (
	_regla("post-blog", "POST", rf"(?:{_COM}/blog|{_COMUNIDAD}/item)", 1, 1),
	_regla("tip", "POST", rf"(?:{_COM}/blog/{_ID}/tipping|{_COMUNIDAD}/tipping|/g/s/blog/tipping)", 5, 60),
	_regla("create-chat", "POST", rf"{_COM}/chat/thread", 1, 60),
	_regla("send-message", "POST", rf"{_COM}/chat/thread/{_ID}/message", 3, 1),
	_regla("edit-message", "POST", rf"{_COM}/chat/thread/{_ID}/message/{_ID}", 5, 1),
	_regla("jl-chat", "POST DELETE", rf"{_COM}/chat/thread/{_ID}/member/{_ID}", 1, 1),
	_regla("blog-comment", "POST", rf"{_COMUNIDAD}/(?:blog|item)/{_ID}/comment(?:/{_ID})?", 1, 1),
	_regla("profile-comment", "POST", rf"{_COM}/user-profile/{_ID}/comment(?:/{_ID})?", 1, 1),
	_regla("jl-community", "POST", rf"{_COMUNIDAD}/community/(?:join|leave)", 1, 1),
	_regla("flag", "POST", rf"(?:/g/s/g-flag|{_COMUNIDAD}/flag)", 10, 60),
	_regla("amino-id-change", "POST", r"/g/s/account/change-amino-id", 1, 60),
	_regla("reaction", "GET POST PUT", rf"{_COMUNIDAD}/(?:chat/thread/{_ID}/message/{_ID}|blog/{_ID})/reaction", 20, 60),
	_regla("shared-folder-upload", "POST", rf"{_COMUNIDAD}/shared-folder/(?:upload|files)", 10, 60),
	_regla("shared-folder-comment", "POST", rf"{_COMUNIDAD}/shared-folder/files/{_ID}/comment", 5, 60),
)


class RateLimiter:
	"""
	Spaces the requests out so the account never goes over the limits of AltAmino (on by default).
	Every client has one in ``client.req.limiter``; turn it off with ``client.req.limiter.enabled = False``.

	**Parameters**
	- rules : The rules; by default, the ones of the server.
	- enabled : False to send everything at once.
	"""

	def __init__(self, rules: tuple[Rule, ...] = RULES, enabled: bool = True):
		self.rules = rules
		self.enabled = enabled
		self._envios: dict[str, deque[float]] = {}
		self._candado = Lock()

	def rule_for(self, method: str, endpoint: str) -> Rule | None:
		"""The rule of a request, or None if it has no limit."""
		ruta = endpoint.split("?", 1)[0]
		for regla in self.rules:
			if method.upper() in regla.methods and regla.pattern.match(ruta):
				return regla
		return None

	def reserve(self, method: str, endpoint: str, now: float | None = None) -> float:
		"""
		Book the next free moment for a request and say how many seconds to wait for it.

		**Parameters**
		- method : GET, POST...
		- endpoint : The route, like /x302/s/blog.
		- now : The current moment (time.monotonic()); for the tests.
		"""
		if not self.enabled:
			return 0.0
		regla = self.rule_for(method, endpoint)
		if regla is None:
			return 0.0
		ahora = time.monotonic() if now is None else now
		with self._candado:
			envios = self._envios.setdefault(regla.tag, deque())
			while envios and envios[0] <= ahora - regla.period:
				envios.popleft()
			espera = 0.0
			if len(envios) >= regla.limit:
				#el hueco se abre cuando sale de la ventana la petición que ocupa su sitio
				espera = envios[-regla.limit] + regla.period - ahora
			envios.append(ahora + espera)
		if espera > 0:
			log.debug(f"[limiter][{regla.tag}] waiting {espera:.2f}s before {method} {endpoint}")
		return max(espera, 0.0)

	def wait(self, method: str, endpoint: str) -> None:
		"""Wait (sleeping the thread) until the request can go."""
		espera = self.reserve(method, endpoint)
		if espera:
			time.sleep(espera)

	async def wait_async(self, method: str, endpoint: str) -> None:
		"""Wait (without blocking the event loop) until the request can go."""
		espera = self.reserve(method, endpoint)
		if espera:
			await asyncio.sleep(espera)
