<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › Tu primer bot</sub>

# Tu primer bot en 5 minutos

Un bot que contesta a `!hola` y da la bienvenida a quien entra a un chat. Solo necesitas
Python 3.11 o más nuevo y una cuenta de AltAmino para el bot.

> [!TIP]
> Usa una cuenta aparte para el bot, no la tuya: así puedes probar sin miedo y el bot tiene su
> propio nombre y foto.

## 1. Instalar (1 minuto)

```bash
mkdir mi-bot && cd mi-bot
python -m venv .venv
.venv/bin/pip install zarpa python-dotenv        # en Windows: .venv\Scripts\pip install ...
```

## 2. Las credenciales (1 minuto)

Crea un archivo `.env`:

```
ZARPA_CORREO=correo-del-bot@ejemplo.com
ZARPA_CLAVE=su-contraseña
ZARPA_DEVICE_ID=
```

> [!WARNING]
> El `.env` tiene la contraseña del bot: añádelo a `.gitignore` y **nunca lo subas**.

Deja `ZARPA_DEVICE_ID` vacío la primera vez: zarpa genera uno y lo muestra en el registro.
Cópialo en el `.env` y no lo cambies más ([por qué](empezar.md#el-device-id)).

## 3. El código (2 minutos)

`bot.py`:

```python
import asyncio
import os

from dotenv import load_dotenv
from zarpa import AsyncClient
from zarpa.objects.args import wsEvent

load_dotenv()
client = AsyncClient(deviceId=os.environ.get("ZARPA_DEVICE_ID") or None)


@client.command(["!hola"])
async def hola(event):
    await event.sub_client.send_message(event.message.chatId, f"¡Hola, {event.message.author.nickname}!")


@client.event(wsEvent.on_group_member_join)
async def bienvenida(event):
    if event.message.author.userId != client.me.auid:
        await event.sub_client.send_message(event.message.chatId, "¡Bienvenido al chat!")


async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    print("Conectado como", client.me.user_profile.nickname)
    await client.socket_wait()


asyncio.run(main())
```

## 4. Encenderlo (1 minuto)

```bash
.venv/bin/python bot.py
```

Entra con tu cuenta a un chat donde esté el bot y escribe `!hola`. Para apagarlo, `Ctrl+C`.

## ¿Y ahora?

- Más eventos (mensajes borrados, llamadas, salas en directo...): [Eventos y comandos](eventos.md).
- Todo lo que se puede pedir a AltAmino: [Funciones](funciones.md).
- Si algo falla: [Errores](errores.md). zarpa ya respeta el límite de peticiones del servidor.
- Bots completos para copiar en [`ejemplos/`](../ejemplos): moderación, un juego, encuestas y
  música en la sala de proyección.

---

<div align="center">

[Índice](README.md) · [Empezar →](empezar.md)

</div>
