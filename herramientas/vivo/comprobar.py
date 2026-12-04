"""Prueba en vivo: inicia sesión en AltAmino y comprueba que lo básico de zarpa sigue funcionando.

Por defecto solo LEE (cuenta, comunidades, chats, monedas, miembros en línea). Con --escritura
además comenta en el muro de la propia cuenta y borra el comentario al acabar.

Las credenciales salen SIEMPRE de variables de entorno, nunca del código ni de la línea de órdenes:

	ZARPA_CORREO, ZARPA_CLAVE, ZARPA_DEVICE_ID   (obligatorias)
	ZARPA_COMUNIDAD                              (opcional: el comId; si no, la primera de la cuenta)

	python herramientas/vivo/comprobar.py
	python herramientas/vivo/comprobar.py --escritura

Usa una cuenta de pruebas: cada comprobación es una petición real a AltAmino.
"""
from __future__ import annotations

import argparse
import asyncio
import os
import sys
from collections.abc import Awaitable, Callable

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

from zarpa import AsyncClient  # noqa: E402

OBLIGATORIAS = ("ZARPA_CORREO", "ZARPA_CLAVE", "ZARPA_DEVICE_ID")


class Resultados:
	def __init__(self) -> None:
		self.fallos = 0

	async def paso(self, nombre: str, funcion: Callable[[], Awaitable[str]]) -> None:
		try:
			detalle = await funcion()
		except Exception as error:  #se apunta y se sigue con el resto
			self.fallos += 1
			print(f"  ✗ {nombre}: {type(error).__name__}: {error}")
		else:
			print(f"  ✓ {nombre}: {detalle}")


async def comprobar(escritura: bool) -> int:
	client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"], socket_enable=False)
	r = Resultados()
	yo = await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
	print(f"Sesión iniciada como {yo.user_profile.nickname}")
	comunidades = await client.get_joined_communities(size=10)
	comId = int(os.environ.get("ZARPA_COMUNIDAD") or (comunidades[0].comId if comunidades else 0))

	async def cuenta() -> str:
		return (await client.get_account_info()).nickname or "?"

	async def monedas() -> str:
		return f"{(await client.get_wallet_info()).totalCoins} monedas"

	async def chats() -> str:
		return f"{len(await client.get_my_chats(size=10))} chats globales"

	await r.paso("cuenta", cuenta)
	await r.paso("comunidades", lambda: _texto(f"{len(comunidades)} unidas"))
	await r.paso("monedas", monedas)
	await r.paso("chats", chats)
	if not comId:
		print("La cuenta no está en ninguna comunidad: se saltan las pruebas de comunidad.")
		return r.fallos
	sub = client.get_community_client(str(comId))

	async def comunidad() -> str:
		return (await client.get_community_info(comId)).name or "?"

	async def en_linea() -> str:
		return f"{len(await sub.get_online_users(size=10))} en línea"

	async def perfil() -> str:
		return f"nivel {(await sub.get_user_info(client.userId)).level}"

	await r.paso(f"comunidad {comId}", comunidad)
	await r.paso("miembros en línea", en_linea)
	await r.paso("perfil en la comunidad", perfil)

	if escritura:
		async def muro() -> str:
			respuesta = await sub.comment_on_wall(client.userId, "Prueba de zarpa: se borra enseguida.")
			await sub.delete_wall_comment(client.userId, respuesta["comment"]["commentId"])
			return "comentado y borrado"

		await r.paso("muro (escritura)", muro)
	print("Todo bien." if not r.fallos else f"{r.fallos} comprobaciones fallaron.")
	return r.fallos


async def _texto(texto: str) -> str:
	return texto


def main(argv: list[str] | None = None) -> int:
	analizador = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	analizador.add_argument("--escritura", action="store_true", help="también comentar y borrar en el muro propio")
	args = analizador.parse_args(argv)
	faltan = [v for v in OBLIGATORIAS if not os.environ.get(v)]
	if faltan:
		print("Faltan variables de entorno: " + ", ".join(faltan))
		return 2
	return 1 if asyncio.run(comprobar(args.escritura)) else 0


if __name__ == "__main__":
	sys.exit(main())
