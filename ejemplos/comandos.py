"""Comandos con prefijo, un middleware que ignora los mensajes del propio bot y un manejador de
errores.

Necesita las variables de entorno ZARPA_DEVICE_ID, ZARPA_CORREO y ZARPA_CLAVE.
"""

import asyncio
import os
import random

from zarpa import AsyncClient
from zarpa.objects.args import wsEvent

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])


@client.middleware(wsEvent.on_text_message)
async def sin_bucles(event):
    #devolver False para el evento: así el bot no se responde a sí mismo
    return event.message.author.userId != client.me.auid


@client.command(["!dado"])
async def dado(event):
    caras = int(event.message.content) if (event.message.content or "").isdigit() else 6
    await event.sub_client.send_message(event.message.chatId, f"🎲 {random.randint(1, max(caras, 2))}")


@client.command(["!perfil"])
async def perfil(event):
    autor = await event.sub_client.get_user_info(event.message.author.userId)
    await event.sub_client.send_message(event.message.chatId, f"{autor.nickname}: nivel {autor.level}, reputación {autor.reputation}")


@client.error_handler()
async def al_fallar(error, event):
    print(f"Falló con «{event.message.content}»: {error!r}")


async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    await client.socket_wait()


if __name__ == "__main__":
    asyncio.run(main())
