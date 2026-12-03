# zarpabot

**Librería de Python para crear bots de [AltAmino](https://altamino.top/)**: inicia sesión, lee y manda mensajes, escucha el chat en tiempo real por websocket y usa la API de comunidades, blogs, chats y moderación. Tiene versión asíncrona (`asyncio`) y síncrona.

[![Pruebas](https://github.com/mihzuk/zarpabot/actions/workflows/pruebas.yml/badge.svg)](https://github.com/mihzuk/zarpabot/actions/workflows/pruebas.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green)

> zarpabot nace del fork de [altamino.py](https://github.com/altamino/altamino.py) de alx0rr, que dejó de mantenerse. Conserva su historial y su licencia, con arreglos y funciones nuevas probadas en vivo. Es la librería con la que funciona [Bigotes](https://github.com/mihzuk/bigotes-bot).

## Instalación

Por ahora se instala desde GitHub (pronto estará en PyPI):

```bash
pip install "zarpabot @ git+https://github.com/mihzuk/zarpabot@v0.1.0"
```

Necesita Python 3.11 o más nuevo.

## Un bot en 15 líneas

```python
import asyncio

from zarpabot import AsyncClient
from zarpabot.objects.args import wsEvent

#guarda el Device ID la primera vez y úsalo siempre: así AltAmino reconoce al bot
client = AsyncClient(deviceId="TU_DEVICE_ID")


@client.event(wsEvent.on_text_message)
async def al_recibir(event):
    if event.message.content == "!hola":
        await event.sub_client.send_message(event.message.chatId, "¡Hola! ᓚᘏᗢ")


async def main():
    await client.login("correo@ejemplo.com", "contraseña")
    await client.socket_wait()


asyncio.run(main())
```

Nunca escribas el correo ni la contraseña en el código que subas: léelos de variables de entorno o de un archivo `.env` que no esté en el repositorio.

## Qué trae

- **Cuenta:** inicio de sesión con correo o SID, perfil, monedero, check-in y lotería.
- **Chat:** mensajes de texto e imágenes, menciones, respuestas, historial, miembros y solo lectura.
- **Tiempo real:** websocket con reconexión, eventos (`wsEvent`) y comandos con su enrutador.
- **Comunidades:** blogs (leer, publicar, editar, borrar, destacados, likes), muros, usuarios y avisos del staff.
- **Moderación:** borrar mensajes con motivo, expulsar, solo lectura y herramientas de curador.
- **Salas:** sala de proyección con lista de vídeos sincronizada.
- **Proxys:** HTTP y SOCKS, también por grupos.

## Diferencias con altamino.py

- Nombre propio: se importa como `zarpabot`, así que puede convivir con `altamino`.
- Importarla no hace peticiones a internet (antes consultaba PyPI en cada `import`).
- Funciones nuevas probadas en vivo: publicar y editar blogs, blogs destacados, leer un blog, sala de proyección y más.
- Pruebas automáticas, versiones con changelog y comprobaciones de seguridad en cada cambio.

Para pasar de `altamino` a `zarpabot`, cambia los imports: `from altamino import ...` pasa a `from zarpabot import ...`.

## Contribuir

Las ideas, los avisos de errores y los pull requests son bienvenidos. Mira [CONTRIBUTING.md](CONTRIBUTING.md) para saber cómo montarla en local, cómo escribir los commits y cómo pasar las pruebas.

## Licencia y créditos

[MIT](LICENSE). zarpabot se basa en altamino.py de **alx0rr** (MIT, 2025): su aviso de copyright se conserva en la licencia.

No es un proyecto oficial de AltAmino.
