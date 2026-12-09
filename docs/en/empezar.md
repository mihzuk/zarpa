<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › Getting started</sub>

# Getting started

## Install

```bash
pip install zarpa
```

It needs Python 3.11 or newer. In a bot in production, pin the version you use (the latest is
on [PyPI](https://pypi.org/project/zarpa/)) so an update doesn't catch you by surprise:

<!-- x-release-please-start-version -->
```bash
pip install "zarpa==0.18.0"
```
<!-- x-release-please-end -->

> [!TIP]
> Can't connect? Check whether the machine reaches AltAmino (DNS, secure connection, API and
> websocket):
>
> ```bash
> python -m zarpa diagnostico
> ```

## The Device ID

AltAmino identifies each device with a Device ID. If you create the client without one, zarpa
generates one and shows it in the log.

> [!IMPORTANT]
> **Save it and always use it.** If it changes on every start, AltAmino may ask for
> verifications or block the account.

```python
from zarpa import AsyncClient

client = AsyncClient(deviceId="THE_DEVICE_ID_YOU_SAVED")
```

## Logging in

With email and password:

```python
await client.login("email@example.com", "password")
```

Or with a session you already have (it doesn't spend a new login). AltAmino asks for the SID
together with the account's ID, so save both after `login` (the session lasts a day):

```python
sid, uid = client.sid, client.userId          #after client.login(...)
await other_client.login_sid(sid, uid)        #later
```

After logging in, `client.me` has the account's data (`client.me.auid` is its ID) and, if the
websocket is enabled (it is by default), zarpa connects to receive the messages.

### Credentials, out of the code

```python
import os

await client.login(os.environ["ZARPA_EMAIL"], os.environ["ZARPA_PASSWORD"])
```

With a `.env` file and the `python-dotenv` library, call `load_dotenv()` first.

> [!WARNING]
> Add `.env` to your `.gitignore`: it has the bot's password.

## Your first bot

```python
import asyncio
import os

from zarpa import AsyncClient
from zarpa.objects.args import wsEvent

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])


@client.event(wsEvent.on_text_message)
async def on_message(event):
    if event.message.content == "!hello":
        await event.sub_client.send_message(event.message.chatId, "Hi!")


async def main():
    await client.login(os.environ["ZARPA_EMAIL"], os.environ["ZARPA_PASSWORD"])
    await client.socket_wait()


asyncio.run(main())
```

- `@client.event(...)` registers a function for a type of event ([Events](eventos.md)).
- `event.sub_client` is the client of the community the message came from ([Clients](clientes.md)).
- `client.socket_wait()` keeps the program alive while the websocket listens.

Next: [Clients](clientes.md).

---

<div align="center">

[← Your first bot](primer-bot.md) · [Index](README.md) · [How do I...? →](preguntas.md)

</div>
