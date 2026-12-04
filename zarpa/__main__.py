"""python -m zarpa diagnostico: comprueba paso a paso si este equipo llega a AltAmino.

No inicia sesión ni manda datos de ninguna cuenta: solo mira el DNS, la conexión segura (TLS) y
que la API y el websocket de AltAmino contesten. Cada paso dice si falló y qué hacer.
"""
from __future__ import annotations

import argparse
import platform
import random
import socket
import ssl
import struct
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from urllib.parse import urlsplit

from zarpa.utils.constants import api_url, ws_url

ESPERA = 10.0
DNS_PUBLICOS = ("1.1.1.1", "8.8.8.8")


def resolver(host: str) -> list[str]:
	"""Las IP de un nombre con el DNS del sistema."""
	return sorted({str(info[4][0]) for info in socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)})


def resolver_con(host: str, servidor: str, espera: float = 5.0) -> list[str]:
	"""Las IPv4 de un nombre preguntando directamente a un DNS público (sin el del sistema)."""
	ident = random.randrange(1 << 16)
	pregunta = struct.pack(">HHHHHH", ident, 0x0100, 1, 0, 0, 0)
	pregunta += b"".join(bytes([len(p)]) + p.encode("ascii") for p in host.split(".")) + b"\x00"
	pregunta += struct.pack(">HH", 1, 1)
	with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
		s.settimeout(espera)
		s.sendto(pregunta, (servidor, 53))
		datos, _ = s.recvfrom(2048)
	if len(datos) < 12 or struct.unpack(">H", datos[:2])[0] != ident:
		raise OSError("respuesta de DNS no válida")
	respuestas = struct.unpack(">H", datos[6:8])[0]
	i = 12
	while datos[i] != 0:  #salta el nombre de la pregunta
		i += datos[i] + 1
	i += 5
	ips = []
	for _ in range(respuestas):
		if datos[i] & 0xC0 == 0xC0:  #nombre comprimido
			i += 2
		else:
			while datos[i] != 0:
				i += datos[i] + 1
			i += 1
		tipo, _clase, _ttl, largo = struct.unpack(">HHIH", datos[i:i + 10])
		i += 10
		if tipo == 1 and largo == 4:
			ips.append(socket.inet_ntoa(datos[i:i + 4]))
		i += largo
	return ips


def tls(host: str) -> str:
	"""Abre una conexión segura con el servidor y devuelve la versión de TLS."""
	contexto = ssl.create_default_context()
	with socket.create_connection((host, 443), timeout=ESPERA) as crudo:
		with contexto.wrap_socket(crudo, server_hostname=host) as seguro:
			return seguro.version() or "TLS"


def contesta(url: str) -> int:
	"""El código HTTP con el que contesta una URL (sin firmar, AltAmino suele dar 400: basta con que conteste)."""
	peticion = urllib.request.Request(url, headers={"User-Agent": "zarpa-diagnostico"})
	try:
		with urllib.request.urlopen(peticion, timeout=ESPERA) as respuesta:
			return int(respuesta.status)
	except urllib.error.HTTPError as e:
		return int(e.code)


class Informe:
	def __init__(self, escribir: Callable[[str], None]) -> None:
		self.escribir = escribir
		self.fallos = 0

	def paso(self, nombre: str, accion: Callable[[], str], consejo: str) -> bool:
		inicio = time.monotonic()
		try:
			detalle = accion()
		except Exception as e:  #cualquier fallo de este paso se cuenta y se explica
			self.fallos += 1
			self.escribir(f"[FALLA] {nombre}: {type(e).__name__}: {e}")
			self.escribir(f"        -> {consejo}")
			return False
		self.escribir(f"[OK]    {nombre}: {detalle} ({(time.monotonic() - inicio) * 1000:.0f} ms)")
		return True


def diagnostico(escribir: Callable[[str], None] = print) -> int:
	"""Hace las comprobaciones y devuelve cuántas fallaron."""
	from zarpa import __version__
	informe = Informe(escribir)
	escribir(f"zarpa {__version__} · Python {platform.python_version()} · {platform.system()} {platform.release()}")
	api_host = urlsplit(api_url).hostname or ""
	ws_host = urlsplit(ws_url).hostname or ""
	#cada paso se ejecuta al momento: las lambdas ven el host de su vuelta
	for host in dict.fromkeys((api_host, ws_host)):
		dns_bien = informe.paso(f"DNS de {host}", lambda: ", ".join(resolver(host)),
		                        "el DNS de esta red no encuentra AltAmino: mira abajo si un DNS público sí.")
		if not dns_bien:
			for servidor in DNS_PUBLICOS:
				informe.paso(f"DNS público {servidor} para {host}", lambda: ", ".join(resolver_con(host, servidor)) or "sin IPv4",
				             "tampoco con un DNS público: revisa la conexión a internet o el firewall.")
			escribir("        Si el DNS público sí lo encuentra, cambia el DNS de tu red o del equipo a 1.1.1.1 u 8.8.8.8")
			escribir("        (en Android: Ajustes > Red > DNS privado > one.one.one.one). Algunas redes bloquean los dominios .top.")
			continue
		informe.paso(f"Conexión segura con {host}", lambda: tls(host),
		             "el DNS va bien pero la conexión segura no: revisa la fecha y hora del equipo, un proxy, VPN o firewall.")
	informe.paso("API de AltAmino", lambda: f"contesta (HTTP {contesta(api_url + '/g/s/community/info')})",
	             "el servidor no contesta: puede estar caído o bloqueado en esta red.")
	informe.paso("Websocket de AltAmino", lambda: f"contesta (HTTP {contesta('https://' + ws_host + '/')})",
	             "el websocket no contesta: sin él el bot no recibe mensajes.")
	escribir("Todo bien: este equipo llega a AltAmino." if not informe.fallos else
	         f"{informe.fallos} comprobación(es) fallaron: arriba dice cuáles y qué hacer.")
	return informe.fallos


def main(argv: Sequence[str] | None = None) -> int:
	parser = argparse.ArgumentParser(prog="python -m zarpa", description="Herramientas de zarpa.")
	sub = parser.add_subparsers(dest="orden", required=True)
	sub.add_parser("diagnostico", help="Comprueba si este equipo llega a AltAmino (DNS, TLS, API y websocket).")
	parser.parse_args(argv)
	return 1 if diagnostico() else 0


if __name__ == "__main__":
	sys.exit(main())
