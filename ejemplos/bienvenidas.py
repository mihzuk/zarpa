"""Saluda a quien entra a un chat, mencionándolo.

Necesita las variables de entorno ZARPA_DEVICE_ID, ZARPA_CORREO y ZARPA_CLAVE.
"""

import asyncio
import os

from zarpa import AsyncClient
from zarpa.objects.args import wsEvent

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])


@client.event(wsEvent.on_group_member_join)
async def al_entrar(event):
    persona = event.message.author
    if persona.userId == client.me.auid:
        return
    #<@ y @> marcan la mención en el texto; mentionUserIds dice a quién avisa
    await event.sub_client.send_message(
        event.message.chatId,
        f"¡Bienvenido, <@{persona.nickname}@>! Pásate por las normas antes de escribir.",
        mentionUserIds=[persona.userId],
    )


async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    await client.socket_wait()


if __name__ == "__main__":
    asyncio.run(main())
