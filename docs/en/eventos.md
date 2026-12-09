<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › Events and commands</sub>

# Events and commands

With the websocket enabled (`socket_enable=True`, the default), zarpa receives what happens in
the chats in real time and calls the functions you register.

## Listening to an event

```python
from zarpa.objects.args import wsEvent


@client.event(wsEvent.on_text_message)
async def on_message(event):
    message = event.message
    print(message.author.nickname, "said", message.content, "in", message.chatId)
```

One function can be registered for several events, and one event can have several functions.

### The most used events

| Event | When |
|---|---|
| `on_text_message` | A text message. |
| `on_image_message`, `on_voice_message`, `on_sticker_message` | Image, voice note, sticker. |
| `on_delete_message` | Someone deleted their message. |
| `on_text_message_removed_by_admin`, `on_chat_removed_message` | The staff removed a message. |
| `on_group_member_join`, `on_group_member_leave` | Someone joins or leaves a chat. |
| `on_chat_invite` | The account is invited to a chat: `event.payload.chatId`, `event.comId` and who invited in `event.payload.uid` / `event.payload.nickname`. |
| `on_message_notification` | Notice of a new message (also from chats nobody is looking at). |
| `typing_start`, `typing_end`, `recording_start`, `recording_end` | Someone types or records a voice note. |
| `on_screen_room_start`, `on_voice_chat_start`... | Screening rooms and calls. |
| `ANY` | Every event. |

The full list is in `wsEvent.ALL`; your editor autocompletes it when you type `wsEvent.`.

### What `event` brings

- `event.message`: the message (`content`, `chatId`, `messageId`, `type`, `author`...).
- `event.message.author`: who sent it (`userId`, `nickname`, `role`, `level`, `icon`...).
- `event.comId`: the community.
- `event.sub_client`: that community's client, to answer.
- `event.payload`: the content of notifications.
- `event.data`: the event as it arrived, in case you need something without an attribute.

## Commands

`client.command([...])` registers a function for the messages that start with any of those
texts (case-insensitive). The function gets the message **without the command**:

```python
@client.command(["!say", "!echo"])
async def say(event):
    #"!say hi everyone" → event.message.content == "hi everyone"
    await event.sub_client.send_message(event.message.chatId, event.message.content or "Say what?")
```

## Middlewares

They run before the handlers. If one returns `False`, the event stops there:

```python
@client.middleware(wsEvent.on_text_message)
async def ignore_my_messages(event):
    return event.message.author.userId != client.me.auid
```

Without a type (`@client.middleware()`) it applies to every event.

## Errors

If a handler raises an exception, zarpa logs it and goes on with the other events. To handle it
yourself:

```python
@client.error_handler()
async def on_error(error, event):
    print("Failed with", event.message.content, ":", error)
```

## Routers: the bot in several files

A `Router` groups handlers and commands; then you add them to the client:

```python
#games.py
from zarpa.ws._async.router import AsyncRouter

router = AsyncRouter()


@router.command(["!dice"])
async def dice(event):
    ...

#main.py
from games import router as games

client.add_routers(games)
```

## Real-time actions

Besides listening, the websocket shows actions:

```python
await client.typing(chat_id, com_id)        #"typing..."
await client.stop_typing(chat_id, com_id)
await client.recording(chat_id, com_id)     #"recording audio..."
await client.stop_recording(chat_id, com_id)
await client.online(com_id)                 #show up online in the community
```

And the screening rooms: `start_screening_room`, `set_screening_playlist`, `join_live_chat`,
`leave_live_chat`.

> [!NOTE]
> These actions handle the room (who's there, the queue, the video list), not the audio or the
> video: those go through Agora from the presenter's phone, and today they reach nobody because
> of a bug on AltAmino's side. The [README](https://github.com/mihzuk/zarpa#salas-de-voz-vídeo-y-proyección)
> explains it (in Spanish).

### Live rooms and open chats

| Action | What it does | The server answers |
|---|---|---|
| `open_chat` / `close_chat` | Tell that the account has a chat open on screen, or closed it. | `chat_opened`, `live_users` / `chat_closed` |
| `mark_chat_read` | Mark a chat as read without going through the API. | — |
| `get_live_users` | Who is in a chat's live room (presenter or viewer). | `live_users` |
| `request_to_speak` | Ask to speak in a room (it stays 15 minutes in the queue). | `speak_request_sent`; to the organizers, `speak_requests` |
| `approve_speaker` | Let someone in the queue speak (host or co-hosts). | `speak_request_approved`; to them, `speak_approved` |
| `reject_speaker` | Take someone out of the queue, or withdraw your own request. | `speak_request_rejected` |
| `clear_speak_requests` | Empty the queue (host or co-hosts). | `speak_requests_cleared` |
| `remove_presenter` | Take the presentation away from someone (they become a viewer). | `presenter_removed`; to them, `my_presentation_removed` |

The answers are listened to by name, like any event:

```python
from zarpa.objects.args import wsEvent

@client.event(wsEvent.live_users)
async def in_the_room(ev):
    presenters = [u["userProfile"]["uid"] for u in ev.data["userList"] if u["joinRole"] == 1]

@client.event(wsEvent.speak_requests)
async def queue(ev):
    for profile in ev.data["userProfileList"]:
        await client.approve_speaker(ev.data["threadId"], ev.data["ndcId"], profile["uid"])
```

Other room names: `live_user_joined`, `live_user_left`, `live_role_changed`,
`live_channel_type` / `live_channel_type_changed`, `live_closed`, `screening_playlist`,
`screening_playlist_saved` and `live_channel` (the audio and video channel).

Next: [Functions](funciones.md).

---

<div align="center">

[← Clients](clientes.md) · [Index](README.md) · [Functions →](funciones.md)

</div>
