<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › Clientes</sub>

# Clientes

zarpa tiene dos niveles de cliente:

| Cliente | Para qué |
|---|---|
| `AsyncClient` (o `Client`) | La cuenta: iniciar sesión, el websocket, tus comunidades, tus chats globales, subir archivos. |
| `AsyncSubClient` (o `SubClient`) | Una comunidad concreta: sus chats, blogs, usuarios y moderación. |

## El cliente de una comunidad

```python
sub = client.get_community_client(302)   #el ID de la comunidad (ndcId)

await sub.send_message(chat_id, "Hola")
perfil = await sub.get_user_info(user_id)
```

En los eventos ya viene hecho: `event.sub_client` es el de la comunidad del mensaje.

Para saber el ID de una comunidad a partir de su enlace:

```python
info = await client.get_from_link("http://altamino.top/c/MinecraftES")
print(info.comId)
```

## El cliente global

Los chats privados y los blogs que no son de ninguna comunidad están en el ámbito global de
AltAmino. `client.get_global_client()` da un cliente con **todas las funciones del de comunidad**
(mensajes, editar y borrar, reacciones, propinas, comentarios, me gusta, encuestas, coanfitriones,
fijar chats...) que trabaja ahí:

```python
glob = client.get_global_client()

chats = await glob.get_my_chats()
await glob.send_message(chats[0].chatId, "Hola por privado")
await glob.comment_on_wall(user_id, "¡Gracias por seguirme!")
await glob.check_in()   #en global es la recompensa diaria de la cartera
```

AltAmino responde a las rutas globales con el mismo código que a las de comunidad. Lo que solo
existe en una comunidad (moderación, rankings, wikis, carpeta compartida...) responde con un error.
`glob.is_global` dice si un cliente es el global.

## Lo que devuelven las funciones

Muchas funciones devuelven objetos con los campos como atributos (`blog.title`, `wiki.author.nickname`,
`mensaje.messageId`), que el editor puede autocompletar. Esos objetos también se leen como el
diccionario de la respuesta de AltAmino, así que vale cualquiera de las dos formas:

```python
wiki = await sub.get_wiki_info(wiki_id)
wiki.title            #con atributos
wiki["label"]         #o como diccionario
wiki.get("keywords")
wiki.data             #la respuesta completa, tal cual
```

Devuelven objetos los blogs, wikis, comentarios, chats, mensajes, perfiles y comunidades, y también
la tienda (`StoreItem`, `StoreSection`), los stickers (`StickerCollection`, `Sticker`), las burbujas
(`ChatBubble`, `ChatBubbleTemplate`), los marcos (`AvatarFrame`), las propinas (`Tipper`), las visitas
(`Visitor`), la gente conectada (`LiveLayer`), las categorías (`BlogCategory`, `WikiCategory`,
`CatalogCategory`), las reacciones (`Reaction`), los marcadores (`Bookmark`), la carpeta compartida
(`SharedFile`, `SharedFolder`), los clubs de fans (`FanClub`, `Fan`), los reportes (`ReportLog`), los
avisos (`Notice`) y las notificaciones al móvil (`PushSetting`). Todos están en `zarpa.objects.resp`:

```python
for propina in await sub.get_blog_tippers(blog_id):
    print(propina.user.nickname, propina.totalCoins)

categoria = await sub.get_catalog_category(categoria_id)
print(categoria.category.title, [w.title for w in categoria.wikis])
```

Siguen siendo un `dict` (y lo dicen en su firma, `-> dict`) la respuesta de las acciones (dar like,
borrar, editar...) y lo que no tiene una forma fija: la configuración de la comunidad, sus
estadísticas o el esquema de sus módulos.

## Asíncrono o síncrono

- **`AsyncClient`** (recomendado): usa `asyncio`, así que un bot atiende muchos chats a la vez
  sin bloquearse. Todas las funciones se llaman con `await`.
- **`Client`**: síncrono, sin `await`. Más sencillo para scripts cortos. Tiene las mismas
  funciones que el asíncrono: se generan a partir de él. Para recorrer listas, `paginate_sync`.

```python
from zarpa import Client

client = Client(deviceId="...")
client.login("correo@ejemplo.com", "contraseña")
sub = client.get_community_client(302)
sub.send_message(chat_id, "Hola")
```

## Opciones del cliente

```python
AsyncClient(
    deviceId="...",                 #el tuyo, siempre el mismo
    user_agent="...",               #el de la app por defecto
    accept_language="en-us",
    community_language="en",
    socket_enable=True,             #False: sin websocket (solo peticiones)
    proxy=None,                     #ver proxys.md
)
```

## Estado compartido

`client.state` es un diccionario seguro para guardar datos entre eventos, con caducidad
opcional en segundos:

```python
await client.state.set("ultimo_saludo", chat_id, ttl=60)
ultimo = await client.state.get("ultimo_saludo")
```

(En el cliente síncrono, sin `await`.)

Siguiente: [Eventos y comandos](eventos.md).

---

<div align="center">

[← ¿Cómo hago...?](preguntas.md) · [Índice](README.md) · [Eventos y comandos →](eventos.md)

</div>
