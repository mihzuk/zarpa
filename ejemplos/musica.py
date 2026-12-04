"""Música en la sala de proyección: «!pon <id de YouTube> [título]» la añade a la lista y la pone.

Cada miembro reproduce el vídeo en su propia app: el bot solo manda la lista de reproducción.
Necesita las variables de entorno ZARPA_DEVICE_ID, ZARPA_CORREO y ZARPA_CLAVE.
"""

import asyncio
import os

from zarpa import AsyncClient

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])
listas: dict[str, list[tuple[str, str]]] = {}  #chatId -> [(id de YouTube, título)]


@client.command(["!pon"])
async def poner(event):
    chat, comunidad = event.message.chatId, event.comId
    partes = (event.message.content or "").split(maxsplit=1)
    if not partes:
        await event.sub_client.send_message(chat, "Uso: !pon <id de YouTube> [título]")
        return
    video = partes[0].rsplit("v=", 1)[-1].rsplit("/", 1)[-1]  #vale el id o el enlace
    titulo = partes[1] if len(partes) > 1 else video
    if chat not in listas:
        await client.start_screening_room(chat, comunidad)  #el bot pasa a ser quien la controla
        listas[chat] = []
    listas[chat].append((video, titulo))
    await client.set_screening_playlist(chat, comunidad, listas[chat], index=len(listas[chat]) - 1)
    await event.sub_client.send_message(chat, f"▶ Suena: {titulo}")


@client.command(["!pausa"])
async def pausa(event):
    lista = listas.get(event.message.chatId)
    if lista:
        await client.set_screening_playlist(event.message.chatId, event.comId, lista, index=len(lista) - 1, playing=False)


async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    await client.socket_wait()


if __name__ == "__main__":
    asyncio.run(main())
