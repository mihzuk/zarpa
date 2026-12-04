"""Un juego por chat: «!adivina» piensa un número del 1 al 100 y cada mensaje con un número es un intento.

Necesita las variables de entorno ZARPA_DEVICE_ID, ZARPA_CORREO y ZARPA_CLAVE.
"""

import asyncio
import os
import random

from zarpa import AsyncClient
from zarpa.objects.args import wsEvent

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])
partidas: dict[str, dict] = {}  #chatId -> {"numero", "intentos"}


@client.command(["!adivina"])
async def empezar(event):
    chat = event.message.chatId
    partidas[chat] = {"numero": random.randint(1, 100), "intentos": 0}
    await event.sub_client.send_message(chat, "Pensé un número del 1 al 100. ¡Escribid números para adivinarlo!")


@client.event(wsEvent.on_text_message)
async def intento(event):
    mensaje = event.message
    partida = partidas.get(mensaje.chatId)
    texto = (mensaje.content or "").strip()
    if partida is None or not texto.isdigit() or mensaje.author.userId == client.me.auid:
        return
    partida["intentos"] += 1
    numero = int(texto)
    if numero == partida["numero"]:
        del partidas[mensaje.chatId]
        respuesta = f"¡{mensaje.author.nickname} acertó! Era el {numero} ({partida['intentos']} intentos)."
    else:
        respuesta = "Más alto ⬆" if numero < partida["numero"] else "Más bajo ⬇"
    await event.sub_client.send_message(mensaje.chatId, respuesta, replyId=mensaje.messageId)


async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    await client.socket_wait()


if __name__ == "__main__":
    asyncio.run(main())
