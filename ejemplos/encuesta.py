"""«!encuesta Pregunta | opción 1 | opción 2» publica una encuesta en la comunidad del chat.

Necesita las variables de entorno ZARPA_DEVICE_ID, ZARPA_CORREO y ZARPA_CLAVE.
"""

import asyncio
import os

from zarpa import AsyncClient

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])


@client.command(["!encuesta"])
async def encuesta(event):
    partes = [p.strip() for p in (event.message.content or "").split("|") if p.strip()]
    chat = event.message.chatId
    if len(partes) < 3:
        await event.sub_client.send_message(chat, "Uso: !encuesta Pregunta | opción 1 | opción 2")
        return
    pregunta, opciones = partes[0], partes[1:]
    blog = await event.sub_client.create_poll(pregunta, opciones, content=f"Propuesta de {event.message.author.nickname}")
    enlace = await event.sub_client.get_share_link(blog.blogId)
    await event.sub_client.send_message(chat, f"Encuesta publicada: {enlace}")


async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    await client.socket_wait()


if __name__ == "__main__":
    asyncio.run(main())
