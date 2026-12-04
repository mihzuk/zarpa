# zarpa

**Librería de Python para crear bots de [AltAmino](https://altamino.top/)**: inicia sesión, lee y manda mensajes, escucha el chat en tiempo real por websocket y usa la API de comunidades, blogs, chats y moderación. Tiene versión asíncrona (`asyncio`) y síncrona.

[![Pruebas](https://github.com/mihzuk/zarpa/actions/workflows/pruebas.yml/badge.svg)](https://github.com/mihzuk/zarpa/actions/workflows/pruebas.yml)
[![PyPI](https://img.shields.io/pypi/v/zarpa)](https://pypi.org/project/zarpa/)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Licencia MIT](https://img.shields.io/badge/licencia-MIT-green)

> zarpa nace del fork de [altamino.py](https://github.com/altamino/altamino.py) de alx0rr, que dejó de mantenerse. Conserva su historial y su licencia, con arreglos y funciones nuevas probadas en vivo. Es la librería con la que funciona [Bigotes](https://github.com/mihzuk/bigotes-bot).

## Instalación

```bash
pip install zarpa
```

Necesita Python 3.11 o más nuevo. La [documentación](docs/README.md) explica todo paso a paso, y en [`ejemplos/`](ejemplos) hay bots completos.

## Un bot en 15 líneas

```python
import asyncio

from zarpa import AsyncClient
from zarpa.objects.args import wsEvent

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

## Documentación

- [Tu primer bot en 5 minutos](docs/primer-bot.md): de cero a un bot que contesta.
- [Empezar](docs/empezar.md): instalar, el Device ID, iniciar sesión y el primer bot.
- [Clientes](docs/clientes.md): el de la cuenta y el de cada comunidad, asíncrono o síncrono.
- [Eventos y comandos](docs/eventos.md): el chat en tiempo real, comandos, middlewares y routers.
- [Funciones](docs/funciones.md): todo lo que se puede pedir a AltAmino, por temas.
- [Errores](docs/errores.md), [Proxys](docs/proxys.md) y [Registro](docs/registro.md).

## Qué trae

- **Cuenta:** inicio de sesión con correo o SID, perfil, monedero, check-in y lotería.
- **Chat:** mensajes de texto, imágenes y notas de voz, menciones, respuestas, historial, miembros, coanfitriones y solo lectura.
- **Tiempo real:** websocket con reconexión, eventos (`wsEvent`) y comandos con su enrutador.
- **Comunidades:** blogs (leer, publicar con imágenes, editar, borrar, destacados, de un usuario, likes), muros, usuarios y avisos del staff.
- **Moderación:** borrar mensajes con motivo, expulsar, solo lectura y herramientas de curador.
- **Salas:** sala de proyección con lista de vídeos sincronizada.
- **Proxys:** HTTP y SOCKS, también por grupos.
- **Tipos:** marcada con `py.typed`, el editor y mypy conocen todo lo que devuelve.

## Diferencias con altamino.py

- Nombre propio: se importa como `zarpa`, así que puede convivir con `altamino`.
- Importarla no hace peticiones a internet (antes consultaba PyPI en cada `import`).
- Funciones nuevas probadas en vivo: publicar y editar blogs, blogs destacados, leer un blog, sala de proyección y más.
- Pruebas automáticas, versiones con changelog y comprobaciones de seguridad en cada cambio.

Para pasar de `altamino` a `zarpa`, cambia los imports: `from altamino import ...` pasa a `from zarpa import ...`.

## Contribuir

Las ideas, los avisos de errores y los pull requests son bienvenidos. Mira [CONTRIBUTING.md](CONTRIBUTING.md) para saber cómo montarla en local, cómo escribir los commits y cómo pasar las pruebas.

## Licencia y créditos

[MIT](LICENSE). zarpa se basa en altamino.py de **alx0rr** (MIT, 2025): su aviso de copyright se conserva en la licencia.

No es un proyecto oficial de AltAmino.
