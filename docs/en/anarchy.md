<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › Anarchy</sub>

# Anarchy bots

[Anarchy](https://anarchyapps.org) is another community app, similar to AltAmino, with an
**official bot API**. zarpa ships it as `zarpa.anarchy`: the same `pip install zarpa`, another
platform.

> [!IMPORTANT]
> Anarchy **is not AltAmino**: the rest of this documentation (`AsyncClient`, `SubClient`, the
> websocket) is for AltAmino and does not work on Anarchy. For Anarchy use only `zarpa.anarchy`.

On AltAmino the bot is a normal account that logs in with email and password. On Anarchy the bot is
a **special account with the BOT badge** and a token: it does not log in, has no Device ID or
websocket, and can only do what its API allows.

| | AltAmino (`zarpa`) | Anarchy (`zarpa.anarchy`) |
|---|---|---|
| The account | A normal account (email and password) | A bot with the BOT badge and an `anb_…` token |
| Receiving messages | Websocket | Long polling (`GET /events`) or a signed webhook |
| Where it is | Wherever the account joins | Only in the public chats where a leader added it |
| Private chats and groups | Yes | No |
| History and members | Yes | No: only what arrives as an event |
| Buttons | No | Up to 5 per message |
| Photos and embeds | Photos | Photos and cards (embeds) |
| Moderation | Yes (with permissions) | No: it cannot delete, mute or kick anyone |
| Voice rooms | Yes | Only the community bot, and only to play audio |

## The two kinds of bot

- **Developer bot**: you register it in the app, in *Settings › Developers* (up to 3 per account,
  adults only). A community leader adds it to a public chat (up to 5 bots per chat) and it receives
  **every text** people write in those chats.
- **Community bot**: one per community, created by the Agent in *ACM › Community bot*. It can also
  join the **live voice and video rooms** and play audio. By default it only receives what is
  addressed to it (commands, mentions and replies to its messages); reading the whole chat is a
  separate permission given by the Agent.

## Your first Anarchy bot

1. In the app: *Settings › Developers*, create the bot. The token (`anb_…`) is shown **only once**:
   keep it. Leave the webhook empty: the bot then polls its events and needs no server.
2. Create a community with a public chat (you are its leader) and add the bot with its `botId`.
3. Put the token in an environment variable (`ANARCHY_BOT_TOKEN`) and run:

```python
import asyncio, os
from zarpa.anarchy import AnarchyBot, Button

bot = AnarchyBot(os.environ["ANARCHY_BOT_TOKEN"], cursor_file="cursor.txt")

@bot.command("ping")
async def ping(event):
    await bot.send(event.thread_id, "pong", reply_to=event.message_id,
                   buttons=[Button("again", "Again")])

@bot.on("interaction")
async def tap(event):
    if event.button_id == "again":
        await bot.send(event.thread_id, f"pong, {event.user.nickname}")
        await bot.edit(event.thread_id, event.message_id, remove_buttons=True)

asyncio.run(bot.run())
```

`run()` checks the token (`GET /me`), long-polls the events and calls your functions. With
`cursor_file` it remembers where it is: after a restart nothing is lost or repeated.

> [!TIP]
> The full example, with polls that only staff can close, is in
> [`ejemplos/anarchy_votacion.py`](../../ejemplos/anarchy_votacion.py).

## Events

`@bot.on("type")` listens to an event type (without a type, to all) and `@bot.command("name")` to a
command. The server already splits the command with the bot prefix (`!` by default): `!play lofi`
arrives as `event.command.name == "play"` and `event.command.text == "lofi"`.

| Type | When | What it brings |
|---|---|---|
| `message` | A new text from a person | `message` (with `author`), `trigger`, `command` |
| `message.edited` | A person edited a text | The same; commands do not run again |
| `message.deleted` | A message was deleted (bots that read everything) | `message_id`: delete your copy |
| `interaction` | Someone tapped a button of the bot | `message_id`, `button_id`, `label`, `user` |
| `thread.added` / `thread.removed` | The bot was added to or removed from a chat | `thread_title` |
| `room.join` / `room.leave` / `room.speaker` | Activity in the live room (community) | `user`, `speaker` |
| `room.ready` / `room.kicked` / `room.end` | The bot can play / was removed / the room ended | `retry_after` |
| `ping` | The webhook test (`test_event()`) | Nothing else |

New types and fields can appear: zarpa does not fail on them and keeps them in `event.raw`.

`author.role` is the role in the community (`100` Agent, `101` leader, `102` curator) and
`author.is_staff` says whether it is one of the three. `@bot.command("announce", staff_only=True)`
only answers staff. A button tap does **not** carry the role of who tapped it.

## Sending messages

| Function | What it does |
|---|---|
| `send(thread_id, text, buttons=, reply_to=)` | A text of 1 to 2000 characters, with up to 5 buttons and a quote. |
| `send_photo(thread_id, image)` | A photo alone (bytes are uploaded first, or a `media.url`). |
| `send_embed(thread_id, Embed(...), content=, buttons=)` | A card with title, description, fields, color and image. |
| `upload_image(bytes)` | Uploads an image (PNG, JPEG, WebP or GIF up to 512 KB) and returns its URL. |
| `edit(thread_id, message_id, content=, remove_buttons=)` | Edits the text (15 minutes) or removes buttons (always). |
| `delete(thread_id, message_id)` | Deletes a message of the bot. |
| `message(thread_id, message_id)` | Reads a message the bot can see. |

Buttons can only be removed, never added or changed: for new buttons, send another message. Every
send carries an `Idempotency-Key`, the same on every retry, so a retry never posts twice.

```python
from zarpa.anarchy import Embed, EmbedField

await bot.send_embed(thread_id, Embed(
    title="Game over", description="Ana won the final round.", color="#7E1F33",
    fields=[EmbedField("Points", "12", inline=True), EmbedField("Streak", "3", inline=True)],
    image=open("podium.png", "rb").read()), content="Result:")
```

## The profile

`update_profile(name=, status=, command_prefix=, bio=, accent_color=, ...)` changes the name, the
status shown over its seat, the command prefix and the bio (with `[B]`, `[C]`, `[IMG=refId]`).
`set_icon(bytes)`, `set_cover(bytes)` and `add_gallery_image(bytes)` change the picture, the cover
and the gallery; `get_profile()` reads it. The BOT badge cannot be removed and nothing may
impersonate the staff.

## Live rooms (community bot)

`live_rooms()` lists the rooms, `join_room(thread_id)` gives a 60 s LiveKit grant (`url` and
`token`) and `leave_room(thread_id)` leaves. Connect with a LiveKit SDK (for example `livekit` for
Python) and publish your audio when `room.ready` arrives. The bot hears nobody; if the host removes
it, `room.kicked` arrives and it cannot return to that room for 30 minutes.

## With a webhook

If you set a webhook, Anarchy POSTs each event and polling stops working (`webhook_mode`). Verify
each delivery with the **raw** body and pass it to your functions:

```python
from zarpa.anarchy import verify_webhook

event = verify_webhook(raw_body, headers, os.environ["ANARCHY_WEBHOOK_SECRET"])
if event is None:
    ...  #answer 401
else:
    ...  #answer 2xx within 5 s, then: await bot.dispatch(event)
```

The same event can arrive more than once: drop repeats by `event.event_id`.

## Limits and errors

Every error is an `AnarchyError` with `error` (the stable cause: `not_in_chat`, `rate_limited`,
`edit_window_closed`...), `status`, `message`, `field` and `retry_after`. zarpa retries `429` and
`503` on its own, waiting for `Retry-After`, and network failures.

| Limit | Value |
|---|---|
| Messages per bot | 5 in a row, 1 per second, 300 per hour |
| Messages, edits and deletes per chat | 3 in a row, 1 every 2 s, 60 every 10 minutes |
| Chat images | 1 every 6 s, 100 per hour, 512 KB each |
| `GET /me` and reads | 1 per second, 1200 per hour: call it at start, not in a loop |
| Event queue | 24 h and 1000 events; it stops filling if you do not poll for 24 h |

> [!WARNING]
> Chat text is untrusted: never download a URL someone wrote, nor pass it to a shell or to SQL. The
> token is a password: in an environment variable, never in the repository.

The full API reference is in Anarchy's official documentation:
<https://api.anarchyapps.org/developers/bots>.

---

<div align="center">

[Index](README.md) · [AltAmino functions →](funciones.md)

</div>
