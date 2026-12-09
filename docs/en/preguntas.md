<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › How do I...?</sub>

# How do I...?

The usual questions, each one with the code that solves it. In every example, `client` is the
`AsyncClient` with the session started and `sub` the client of a community
(`sub = client.get_community_client(com_id)`); inside an event, `event.sub_client`. With the
synchronous client (`Client`) it is the same, without `await`.

If you can't find what you're looking for, [Functions](funciones.md) has everything zarpa can ask
AltAmino for, and the [Reference](https://mihzuk.github.io/zarpa/en/referencia/) has every function
with its parameters.

## Connecting

### How do I connect the bot to AltAmino?

To connect (start, run) the bot, log in with the email and password of the bot's account and leave the websocket listening:

```python
import asyncio, os
from zarpa import AsyncClient

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])

async def main():
    await client.login(os.environ["ZARPA_EMAIL"], os.environ["ZARPA_PASSWORD"])
    print("Connected as", client.me.user_profile.nickname)
    await client.socket_wait()   #keeps listening until you stop it

asyncio.run(main())
```

The step by step is in [Your first bot](primer-bot.md).

### Where do I get the Device ID?

Create the client without it the first time: zarpa generates one and shows it in the log. Save it
and always use it, because if it changes on every start AltAmino asks for verifications. More in
[Getting started](empezar.md#the-device-id).

### How do I log in without the password?

With a SID you already have and the ID of its account:

```python
await client.login_sid(sid, user_id)
```

### Where do I keep the password so it isn't in the code?

In environment variables or in a `.env` file (with `python-dotenv`), and never push it to GitHub.
[Getting started](empezar.md#credentials-out-of-the-code) explains it.

### How do I keep the bot from dying if the internet drops?

zarpa reconnects the websocket by itself. If AltAmino doesn't answer when logging in, it raises
`ConnectionFailed`, and you can retry:

```python
from zarpa import exceptions

while True:
    try:
        await client.login(email, password)
        break
    except exceptions.ConnectionFailed:
        await asyncio.sleep(30)
```

`python -m zarpa diagnostico` checks whether the computer reaches AltAmino.

### How do I use a proxy?

```python
from zarpa.objects.args import ProxyConfig

client = AsyncClient(deviceId="...", proxy=ProxyConfig.from_url("socks5://user:password@1.2.3.4:1080"))
```

Several, or only for the websocket: [Proxies](proxys.md).

## Communities

### How do I get the ID of a community (comId)?

From its link:

```python
info = await client.get_from_link("http://altamino.top/c/MinecraftES")
print(info.comId)
```

And the communities the account is in: `await client.get_joined_communities()`.

### How do I join a community?

```python
await client.join_community(com_id)
#if it's private, with its invitation, or asking to join
await client.join_community(com_id, invitationId="...")
await client.request_join_community(com_id, "Hi! I'd like to join")
```

To leave it, `leave_community(com_id)`.

### Can I invite an account to a community?

Not like in the original app: AltAmino doesn't send community invitations as notifications. What exists are invitation links: someone from the staff creates one and the account joins with its code.

```python
invitation = await sub.create_invite_link()               #community staff
await client.join_community(com_id, invitationId=invitation["invitationId"])
#or with the invitation link (or its code)
info = await client.identify_community("https://altamino.top/invite/...")
await client.join_community(info["community"]["ndcId"], invitationId=info["invitationId"])
```

### How do I accept chat invitations?

Right away, with the `on_chat_invite` event (it says who invited), or by looking at the pending ones (in case the account was offline):

```python
@client.event(wsEvent.on_chat_invite)
async def invited(event):
    if event.payload.uid == OWNER:
        await event.sub_client.join_chat(event.payload.chatId)

for chat in await client.get_chat_invitations():      #every community
    await client.get_community_client(chat.comId).join_chat(chat.chatId)
```

To turn one down, `leave_chat(chat.chatId)`. The list doesn't say who invited (only the event does); `chat.author` is the host of the chat.

### How do I do the daily check-in?

```python
await sub.check_in()                          #in a community
await client.check_in_all()                   #in every community of the account
await client.get_global_client().check_in()   #the daily reward of the wallet
```

The lottery is `play_lottery()`, and `repair_check_in()` recovers a lost streak (it costs coins).

## Chats and messages

### How do I send a message?

To send (write) a message in a chat:

```python
await sub.send_message(chat_id, "Hi everyone!")
```

Inside an event: `await event.sub_client.send_message(event.message.chatId, "Hi!")`.

### How do I reply to a message?

To reply to (answer, quote) a message, pass its ID in `replyId`:

```python
await sub.send_message(chat_id, "Answering you", replyId=event.message.messageId)
```

### How do I mention someone?

To mention (tag, ping) someone, put the name between `<@` and `@>` and their ID in `mentionUserIds`:

```python
author = event.message.author
await sub.send_message(chat_id, f"Hi <@{author.nickname}@>", mentionUserIds=[author.userId])
```

### How do I send an image, an audio or a sticker?

```python
with open("cat.png", "rb") as f:
    await sub.send_image(chat_id, f.read(), "Text under the image", contentType="image/png")

with open("note.aac", "rb") as f:
    await sub.send_voice(chat_id, f.read())     #AAC, like the app's voice notes

await sub.send_sticker(chat_id, sticker_id)
```

A photo or video that can be seen only once: `send_view_once(chat_id, file, video=False)`.

### How do I talk to someone in private?

```python
chat = await sub.start_chat([user_id], "Hi! Writing to you in private")
```

Private chats outside the communities go through `client.get_global_client()`.

### How do I get the ID of a chat?

From an event, `event.message.chatId`. From its link, `(await client.get_from_link(link)).objectId`.
And the chats of the account: `await sub.get_my_chats()`.

### How do I read the earlier messages of a chat?

```python
from zarpa import paginate

async for message in paginate(sub.get_chat_messages_page, chat_id, size=100, limit=500):
    print(message.author.nickname, message.content)
```

### How do I edit or delete a message?

```python
await sub.edit_message(chat_id, message_id, "New text")
await sub.delete_message(chat_id, message_id)
#someone else's, as staff, with a reason
await sub.delete_message(chat_id, message_id, asStaff=True, reason="Spam")
```

### How do I react to a message?

```python
await sub.add_reaction(chat_id, message_id, "❤️")
await sub.remove_reaction(chat_id, message_id, "❤️")
```

### How do I change the title, description or background of a chat?

```python
await sub.edit_chat(chat_id, title="Hangout", content="What it's about", announcement="Welcome!", pinAnnouncement=True)
await sub.set_chat_background(chat_id, image_link)
```

Images are uploaded first with `upload_media` (see [How do I upload an image?](#how-do-i-upload-an-image-to-use-it-in-a-blog-or-the-profile)).

### How do I show "typing..." or appear online?

```python
await client.typing(chat_id, com_id)
await client.stop_typing(chat_id, com_id)
await client.online(com_id)
```

## Listening and answering

### How do I make the bot answer a command?

```python
@client.command(["!hello", "!hi"])
async def hello(event):
    await event.sub_client.send_message(event.message.chatId, f"Hi, {event.message.author.nickname}!")
```

The function gets the message without the command: with `!say hello`, `event.message.content` is `"hello"`.

### How do I read every message that arrives?

```python
from zarpa.objects.args import wsEvent

@client.event(wsEvent.on_text_message)
async def on_message(event):
    print(event.message.author.nickname, ":", event.message.content)
```

Every event, with what each one brings: [Events and commands](eventos.md).

### How do I welcome whoever joins a chat?

```python
@client.event(wsEvent.on_group_member_join)
async def welcome(event):
    if event.message.author.userId != client.me.auid:
        await event.sub_client.send_message(event.message.chatId, f"Welcome, {event.message.author.nickname}!")
```

### How do I keep the bot from answering itself?

With a middleware that stops its own messages:

```python
@client.middleware(wsEvent.on_text_message)
async def not_myself(event):
    return event.message.author.userId != client.me.auid
```

### How do I know who deleted a message?

Listen to `on_delete_message` (its author deleted it) and `on_text_message_removed_by_admin` (the staff).

### How do I split the bot into several files?

With a `Router` per file and `client.add_routers(...)`: [Routers](eventos.md#routers-the-bot-in-several-files).

### How do I keep data between one message and the next?

`client.state` is a safe dictionary, with an optional expiry:

```python
await client.state.set("last", chat_id, ttl=60)
last = await client.state.get("last")
```

## Coins and store

### How do I donate coins?

Give coins (a tip or donation) to a blog, a wiki or a chat:

```python
await sub.tip_blog(blog_id, 10)
await sub.tip_wiki(wiki_id, 10)
await sub.tip_chat(chat_id, 10)                    #they go to the host, from 1 to 500
await client.tip_global_blog(blog_id, 10)          #a global blog
```

Who has donated: `get_blog_tippers`, `get_wiki_tippers` and `get_chat_tippers`. AltAmino allows 5
tips per minute.

### How many coins do I have?

```python
wallet = await client.get_wallet_info()
print(wallet.totalCoins)
history = await client.get_coin_history()
```

### How do I buy in the store?

See what there is with `get_store_items()` (global) or `sub.get_community_store_items()` and buy
with `buy_global_store_item(objectId, objectType)` or `sub.buy_store_item(objectId, objectType)`. It
spends real coins.

## Blogs and profile

### How do I post a blog?

To post (publish, create) a blog:

```python
await sub.post_blog("Title", "[C]Centered text\n[B]In bold")
```

With images, a poll or a quiz: `post_blog(title, text, images=[...])`, `create_poll` and
`create_quiz`.

### How do I upload an image to use it in a blog or the profile?

```python
with open("cover.jpg", "rb") as f:
    media = await client.upload_media(f)
link = media.mediaValue
await sub.post_blog("With a photo", "Look", images=[link])
```

### How do I comment on or like a blog?

```python
await sub.comment_on_blog(blog_id, "Great one!")
await sub.like_blog(blog_id)
```

### How do I change the bot's name, picture or bio?

To change or edit the profile: the name (nickname), the picture (avatar), the bio or the background:

```python
await sub.edit_profile(nickname="Whiskers", icon=photo_link, content="I'm a bot")
```

The name color and profile effects: `set_name_color(["#FF8A3D"])` and `set_profile_effect(...)`.

### How do I follow someone or see their profile?

```python
profile = await sub.get_user_info(user_id)
print(profile.nickname, profile.level, profile.reputation)
await sub.follow(user_id)
```

### How do I find a user by name?

```python
for user in await sub.search_users("Alex"):
    print(user.nickname, user.userId)
```

## Moderating (staff)

### How do I kick someone out of a chat?

To kick (remove) someone from a chat:

```python
await sub.kick(user_id, chat_id)                       #they can come back
await sub.kick(user_id, chat_id, allowRejoin=False)    #they can't come back
```

You need to be the host or a co-host of the chat.

### How do I ban, warn or strike someone?

To ban, warn or strike (mute for a while) someone:

```python
await sub.warn(user_id, "First warning: no spam")
await sub.strike(user_id, reason="Spam")      #a warning and read-only for a while
await sub.ban_user(user_id)                    #out of the community
await sub.unban_user(user_id)
```

They are for curators and leaders.

### How do I hide a blog, a chat or a profile?

```python
await sub.hide(blogId=blog_id, reason="Content not allowed")
await sub.unhide(blogId=blog_id)
```

### How do I feature a blog or a chat?

```python
from zarpa.objects.args import FeatureDays

await sub.feature(FeatureDays.ONE_DAY, blogId=blog_id)
await sub.unfeature(blogId=blog_id)
```

### How do I make a chat read-only?

```python
await sub.set_view_only(chat_id, True)
```

### How do I see the reports and the moderation history?

`get_reports_page()`, `resolve_reports(object_id)` and `moderation_history(userId=user_id)`.

## Errors

### Why does it ask me to verify the account?

Almost always because the Device ID changes on every start. Always use the same one. If it happens
when sending many things in a row, it's the rate limit: [Rate limit](errores.md#rate-limit).

### How do I catch an error?

```python
from zarpa import exceptions

try:
    await sub.send_message(chat_id, "Hi")
except exceptions.AccessDenied:
    print("No permission")
except exceptions.AminoError as error:
    print("AltAmino said:", error)
```

Every exception and what it means: [Errors](errores.md).

### What do I do if I get `RateLimited`?

Stop and wait two minutes: every new request starts the count again. zarpa already goes slowly by
itself so it doesn't happen.

## More

### Can I use it without `async`?

Yes, with `Client` instead of `AsyncClient`: the same functions without `await`. See
[Async or sync](clientes.md#async-or-sync).

### How do I see what zarpa does inside?

```python
import zarpa
from zarpa.utils import loglevel

zarpa.set_log_level(loglevel.DEBUG)
```

More in [Logging](registro.md).

### Are there example bots?

Yes, in [`ejemplos/`](../../ejemplos): moderation, a game, polls and music in the screening room.

---

<div align="center">

[← Getting started](empezar.md) · [Index](README.md) · [Clients →](clientes.md)

</div>
