<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › Clients</sub>

# Clients

zarpa has two levels of client:

| Client | What for |
|---|---|
| `AsyncClient` (or `Client`) | The account: logging in, the websocket, your communities, your global chats, uploading files. |
| `AsyncSubClient` (or `SubClient`) | One community: its chats, blogs, users and moderation. |

## A community's client

```python
sub = client.get_community_client(302)   #the community's ID (ndcId)

await sub.send_message(chat_id, "Hi")
profile = await sub.get_user_info(user_id)
```

In events it comes ready: `event.sub_client` is the one for the message's community.

To find a community's ID from its link:

```python
info = await client.get_from_link("http://altamino.top/c/MinecraftES")
print(info.comId)
```

## The global client

Private chats and blogs that belong to no community live in AltAmino's global scope.
`client.get_global_client()` gives a client with **all the functions of the community one**
(messages, editing and deleting, reactions, tips, comments, likes, polls, co-hosts, pinning
chats...) that works there:

```python
glob = client.get_global_client()

chats = await glob.get_my_chats()
await glob.send_message(chats[0].chatId, "Hi in private")
await glob.comment_on_wall(user_id, "Thanks for following me!")
await glob.check_in()   #in global it's the wallet's daily reward
```

AltAmino answers the global routes with the same code as the community ones. What only exists
in a community (moderation, rankings, wikis, shared folder...) answers with an error.
`glob.is_global` tells whether a client is the global one.

## What the functions return

Many functions return objects with the fields as attributes (`blog.title`, `wiki.author.nickname`,
`message.messageId`), which your editor can autocomplete. Those objects can also be read as the
dictionary of AltAmino's response, so either way works:

```python
wiki = await sub.get_wiki_info(wiki_id)
wiki.title            #with attributes
wiki["label"]         #or as a dictionary
wiki.get("keywords")
wiki.data             #the whole response, as is
```

Blogs, wikis, comments, chats, messages, profiles and communities return objects, and so do the
store (`StoreItem`, `StoreSection`), stickers (`StickerCollection`, `Sticker`), bubbles
(`ChatBubble`, `ChatBubbleTemplate`), frames (`AvatarFrame`), tips (`Tipper`), visits
(`Visitor`), people online (`LiveLayer`), categories (`BlogCategory`, `WikiCategory`,
`CatalogCategory`), reactions (`Reaction`), bookmarks (`Bookmark`), the shared folder
(`SharedFile`, `SharedFolder`), fan clubs (`FanClub`, `Fan`), reports (`ReportLog`), notices
(`Notice`) and push notifications (`PushSetting`). They're all in `zarpa.objects.resp`:

```python
for tip in await sub.get_blog_tippers(blog_id):
    print(tip.user.nickname, tip.totalCoins)

category = await sub.get_catalog_category(category_id)
print(category.category.title, [w.title for w in category.wikis])
```

What stays a `dict` (and says so in its signature, `-> dict`) is the response of actions (liking,
deleting, editing...) and whatever has no fixed shape: the community's settings, its statistics
or the layout of its modules.

## Async or sync

- **`AsyncClient`** (recommended): uses `asyncio`, so one bot serves many chats at once without
  blocking. Every function is called with `await`.
- **`Client`**: synchronous, no `await`. Simpler for short scripts. It has the same functions as
  the async one: they're generated from it. To go through lists, `paginate_sync`.

```python
from zarpa import Client

client = Client(deviceId="...")
client.login("email@example.com", "password")
sub = client.get_community_client(302)
sub.send_message(chat_id, "Hi")
```

## Client options

```python
AsyncClient(
    deviceId="...",                 #yours, always the same
    user_agent="...",               #the app's by default
    accept_language="en-us",
    community_language="en",
    socket_enable=True,             #False: no websocket (requests only)
    proxy=None,                     #see proxys.md
)
```

## Shared state

`client.state` is a safe dictionary to keep data between events, with optional expiry in
seconds:

```python
await client.state.set("last_greeting", chat_id, ttl=60)
last = await client.state.get("last_greeting")
```

(In the sync client, without `await`.)

Next: [Events and commands](eventos.md).

---

<div align="center">

[← Getting started](empezar.md) · [Index](README.md) · [Events and commands →](eventos.md)

</div>
