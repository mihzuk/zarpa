<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › Your first bot</sub>

# Your first bot in 5 minutes

A bot that answers `!hello` and welcomes whoever joins a chat. All you need is Python 3.11 or
newer and an AltAmino account for the bot.

> [!TIP]
> Use a separate account for the bot, not your own: that way you can test without fear and the
> bot has its own name and picture.

## 1. Install (1 minute)

```bash
mkdir my-bot && cd my-bot
python -m venv .venv
.venv/bin/pip install zarpa python-dotenv        # on Windows: .venv\Scripts\pip install ...
```

## 2. The credentials (1 minute)

Create a `.env` file:

```
ZARPA_EMAIL=bot-email@example.com
ZARPA_PASSWORD=its-password
ZARPA_DEVICE_ID=
```

> [!WARNING]
> The `.env` has the bot's password: add it to `.gitignore` and **never push it**.

Leave `ZARPA_DEVICE_ID` empty the first time: zarpa generates one and shows it in the log.
Copy it into the `.env` and never change it again ([why](empezar.md#the-device-id)).

## 3. The code (2 minutes)

`bot.py`:

```python
import asyncio
import os

from dotenv import load_dotenv
from zarpa import AsyncClient
from zarpa.objects.args import wsEvent

load_dotenv()
client = AsyncClient(deviceId=os.environ.get("ZARPA_DEVICE_ID") or None)


@client.command(["!hello"])
async def hello(event):
    await event.sub_client.send_message(event.message.chatId, f"Hi, {event.message.author.nickname}!")


@client.event(wsEvent.on_group_member_join)
async def welcome(event):
    if event.message.author.userId != client.me.auid:
        await event.sub_client.send_message(event.message.chatId, "Welcome to the chat!")


async def main():
    await client.login(os.environ["ZARPA_EMAIL"], os.environ["ZARPA_PASSWORD"])
    print("Connected as", client.me.user_profile.nickname)
    await client.socket_wait()


asyncio.run(main())
```

## 4. Run it (1 minute)

```bash
.venv/bin/python bot.py
```

Join a chat where the bot is with your own account and type `!hello`. To stop it, `Ctrl+C`.

## What now?

- More events (deleted messages, calls, live rooms...): [Events and commands](eventos.md).
- Everything you can ask AltAmino for: [Functions](funciones.md).
- If something fails: [Errors](errores.md). zarpa already respects the server's rate limit.
- Complete bots to copy in [`ejemplos/`](../../ejemplos): moderation, a game, polls and music
  in the screening room.

---

<div align="center">

[Index](README.md) · [Getting started →](empezar.md)

</div>
