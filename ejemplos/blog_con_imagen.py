"""Sube una imagen y publica un blog con ella de portada (sin websocket: es un script que hace una
cosa y termina).

Uso: python blog_con_imagen.py ID_COMUNIDAD portada.jpg
Necesita las variables de entorno ZARPA_DEVICE_ID, ZARPA_CORREO y ZARPA_CLAVE.
"""

import asyncio
import os
import sys

from zarpa import AsyncClient


async def main(com_id: str, ruta_imagen: str):
    client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"], socket_enable=False)
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    sub = client.get_community_client(com_id)

    with open(ruta_imagen, "rb") as archivo:
        #con un archivo, el tipo se adivina por su nombre; con bytes hay que decirlo: fileType="image/jpeg"
        subida = await sub.upload_media(archivo)

    respuesta = await sub.post_blog(
        "Hola desde zarpa",
        "[C]Este blog lo publicó un bot.\n\n[C]La imagen de arriba se subió con upload_media.",
        images=[subida.mediaValue],
    )
    print("Publicado:", (respuesta.get("blog") or {}).get("blogId"))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
