"""Borra los mensajes con palabras prohibidas o enlaces, avisa y, a la tercera, echa del chat.

La cuenta del bot tiene que ser staff de la comunidad (líder o curador).
Necesita las variables de entorno ZARPA_DEVICE_ID, ZARPA_CORREO y ZARPA_CLAVE.
"""

import asyncio
import os
import re
from collections import Counter

from zarpa import AsyncClient, exceptions
from zarpa.objects.args import wsEvent

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])

PROHIBIDAS = {"spam", "insulto"}
ENLACE = re.compile(r"https?://|www\.", re.I)
AVISOS_PARA_ECHAR = 3
avisos: Counter[tuple[int, str]] = Counter()  #(comunidad, usuario) -> avisos


def motivo(texto: str) -> str | None:
    palabras = set(re.findall(r"\w+", texto.lower()))
    if palabras & PROHIBIDAS:
        return "lenguaje no permitido"
    if ENLACE.search(texto):
        return "enlaces sin permiso"
    return None


@client.event(wsEvent.on_text_message)
async def vigilar(event):
    mensaje = event.message
    if mensaje.author.userId == client.me.auid:
        return
    porque = motivo(mensaje.content or "")
    if porque is None:
        return
    sub = event.sub_client
    try:
        await sub.delete_message(mensaje.chatId, mensaje.messageId, asStaff=True, reason=porque)
    except exceptions.AccessDenied:
        return  #el bot no es staff aquí
    clave = (event.comId, mensaje.author.userId)
    avisos[clave] += 1
    if avisos[clave] >= AVISOS_PARA_ECHAR:
        avisos[clave] = 0
        await sub.kick(mensaje.author.userId, mensaje.chatId, allowRejoin=True)
        await sub.send_message(mensaje.chatId, f"{mensaje.author.nickname} sale del chat por {porque}.")
    else:
        await sub.send_message(
            mensaje.chatId,
            f"<@{mensaje.author.nickname}@>, mensaje borrado por {porque} ({avisos[clave]}/{AVISOS_PARA_ECHAR}).",
            mentionUserIds=[mensaje.author.userId],
        )


async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    await client.socket_wait()


if __name__ == "__main__":
    asyncio.run(main())
