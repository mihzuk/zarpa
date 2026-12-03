"""Bot de eco: repite lo que le escriben después de «!eco».

Necesita las variables de entorno ZARPA_DEVICE_ID, ZARPA_CORREO y ZARPA_CLAVE.
"""

import asyncio
import os

from zarpa import AsyncClient

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])


@client.command(["!eco"])
async def eco(event):
    #al comando le llega el mensaje sin «!eco»
    texto = event.message.content or "¿Qué repito?"
    await event.sub_client.send_message(event.message.chatId, texto, replyId=event.message.messageId)


async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    await client.socket_wait()


if __name__ == "__main__":
    asyncio.run(main())
