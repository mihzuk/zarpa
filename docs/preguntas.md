<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › ¿Cómo hago...?</sub>

# ¿Cómo hago...?

Las preguntas de siempre, cada una con el código que la resuelve. En todos los ejemplos, `client`
es el `AsyncClient` con la sesión iniciada y `sub` el cliente de una comunidad
(`sub = client.get_community_client(com_id)`); dentro de un evento, `event.sub_client`. Con el
cliente síncrono (`Client`) es igual, sin `await`.

Si no encuentras lo que buscas, en [Funciones](funciones.md) está todo lo que zarpa puede pedir a
AltAmino, y en la [Referencia](https://mihzuk.github.io/zarpa/referencia/), cada función con sus
parámetros.

## Conectarse

### ¿Cómo conecto el bot a AltAmino?

Para conectar (encender, arrancar) el bot, inicia sesión con el correo y la contraseña de la cuenta del bot y deja el websocket escuchando:

```python
import asyncio, os
from zarpa import AsyncClient

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])

async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    print("Conectado como", client.me.user_profile.nickname)
    await client.socket_wait()   #se queda escuchando hasta que lo pares

asyncio.run(main())
```

El paso a paso está en [Tu primer bot](primer-bot.md).

### ¿De dónde saco el Device ID?

Crea el cliente sin él la primera vez: zarpa genera uno y lo enseña en el registro. Guárdalo y
úsalo siempre, porque si cambia en cada arranque AltAmino pide verificaciones. Más en
[Empezar](empezar.md#el-device-id).

### ¿Cómo inicio sesión sin la contraseña?

Con un SID que ya tengas y el ID de su cuenta:

```python
await client.login_sid(sid, user_id)
```

### ¿Dónde guardo la contraseña para no ponerla en el código?

En variables de entorno o en un archivo `.env` (con `python-dotenv`), y nunca lo subas a GitHub.
Lo explica [Empezar](empezar.md#las-credenciales-fuera-del-código).

### ¿Cómo hago que el bot no se caiga si se corta internet?

zarpa vuelve a conectar el websocket solo. Si AltAmino no responde al iniciar sesión, lanza
`ConnectionFailed`, y puedes reintentar:

```python
from zarpa import exceptions

while True:
    try:
        await client.login(correo, clave)
        break
    except exceptions.ConnectionFailed:
        await asyncio.sleep(30)
```

`python -m zarpa diagnostico` comprueba si el equipo llega a AltAmino.

### ¿Cómo uso un proxy?

```python
from zarpa.objects.args import ProxyConfig

client = AsyncClient(deviceId="...", proxy=ProxyConfig.from_url("socks5://usuario:clave@1.2.3.4:1080"))
```

Varios, o solo para el websocket: [Proxys](proxys.md).

## Comunidades

### ¿Cómo saco el ID de una comunidad (comId)?

Con su enlace:

```python
info = await client.get_from_link("http://altamino.top/c/MinecraftES")
print(info.comId)
```

Y las comunidades en las que está la cuenta: `await client.get_joined_communities()`.

### ¿Cómo entro en una comunidad?

```python
await client.join_community(com_id)
#si es privada, con su invitación, o pidiendo entrar
await client.join_community(com_id, invitationId="...")
await client.request_join_community(com_id, "¡Hola! Quiero entrar")
```

Para salir, `leave_community(com_id)`.

### ¿Se puede invitar a una cuenta a una comunidad?

No como en la app original: AltAmino no manda invitaciones a comunidades como notificación. Lo que hay son enlaces de invitación: alguien del staff crea uno y la cuenta entra con su código.

```python
invitacion = await sub.create_invite_link()               #staff de la comunidad
await client.join_community(com_id, invitationId=invitacion["invitationId"])
#o con el enlace de invitación (o su código)
info = await client.identify_community("https://altamino.top/invite/...")
await client.join_community(info["community"]["ndcId"], invitationId=info["invitationId"])
```

### ¿Cómo acepto las invitaciones a chats?

Al momento, con el evento `on_chat_invite` (dice quién invita), o mirando las pendientes (por si la cuenta estaba desconectada):

```python
@client.event(wsEvent.on_chat_invite)
async def invitado(event):
    if event.payload.uid == DUENO:
        await event.sub_client.join_chat(event.payload.chatId)

for chat in await client.get_chat_invitations():      #todas las comunidades
    await client.get_community_client(chat.comId).join_chat(chat.chatId)
```

Para rechazar una, `leave_chat(chat.chatId)`. La lista no dice quién invitó (solo el evento); `chat.author` es el anfitrión del chat.

### ¿Cómo hago el check-in diario?

```python
await sub.check_in()                          #en una comunidad
await client.check_in_all()                   #en todas las de la cuenta
await client.get_global_client().check_in()   #la recompensa diaria de la cartera
```

La lotería es `play_lottery()`, y `repair_check_in()` recupera la racha perdida (cuesta monedas).

## Chats y mensajes

### ¿Cómo mando un mensaje?

Para mandar (enviar, escribir) un mensaje en un chat:

```python
await sub.send_message(chat_id, "¡Hola a todos!")
```

Dentro de un evento: `await event.sub_client.send_message(event.message.chatId, "¡Hola!")`.

### ¿Cómo respondo a un mensaje?

Para responder (contestar, citar) un mensaje, pasa su ID en `replyId`:

```python
await sub.send_message(chat_id, "Te contesto a ti", replyId=event.message.messageId)
```

### ¿Cómo menciono a alguien?

Para mencionar (etiquetar, nombrar) a alguien, pon el nombre entre `<@` y `@>` y su ID en `mentionUserIds`:

```python
autor = event.message.author
await sub.send_message(chat_id, f"Hola <@{autor.nickname}@>", mentionUserIds=[autor.userId])
```

### ¿Cómo mando una imagen, un audio o un sticker?

Para mandar (enviar) una imagen, una foto, un audio, una nota de voz o un sticker:

```python
with open("gato.png", "rb") as f:
    await sub.send_image(chat_id, f.read(), "Texto debajo de la imagen", contentType="image/png")

with open("nota.aac", "rb") as f:
    await sub.send_voice(chat_id, f.read())     #AAC, como las notas de voz de la app

await sub.send_sticker(chat_id, sticker_id)
```

Una foto o un vídeo que se ve una sola vez: `send_view_once(chat_id, archivo, video=False)`.

### ¿Cómo hablo por privado con alguien?

Para hablar por privado (abrir un chat, escribir un mensaje directo):

```python
chat = await sub.start_chat([user_id], "¡Hola! Te escribo por privado")
```

Los chats privados fuera de las comunidades van con `client.get_global_client()`.

### ¿Cómo saco el ID de un chat?

Desde un evento, `event.message.chatId`. Con su enlace, `(await client.get_from_link(enlace)).objectId`.
Y los chats de la cuenta: `await sub.get_my_chats()`.

### ¿Cómo leo los mensajes anteriores de un chat?

```python
from zarpa import paginate

async for mensaje in paginate(sub.get_chat_messages_page, chat_id, size=100, limit=500):
    print(mensaje.author.nickname, mensaje.content)
```

### ¿Cómo edito o borro un mensaje?

Para editar, borrar o eliminar un mensaje:

```python
await sub.edit_message(chat_id, message_id, "Texto nuevo")
await sub.delete_message(chat_id, message_id)
#el de otro, como staff, con motivo
await sub.delete_message(chat_id, message_id, asStaff=True, reason="Spam")
```

### ¿Cómo reacciono a un mensaje?

Para reaccionar a un mensaje con un emoji:

```python
await sub.add_reaction(chat_id, message_id, "❤️")
await sub.remove_reaction(chat_id, message_id, "❤️")
```

### ¿Cómo cambio el título, la descripción o el fondo de un chat?

Para cambiar o editar el título, la descripción, el anuncio o el fondo de un chat:

```python
await sub.edit_chat(chat_id, title="Charla", content="De qué va", announcement="¡Bienvenidos!", pinAnnouncement=True)
await sub.set_chat_background(chat_id, enlace_de_la_imagen)
```

Las imágenes se suben antes con `upload_media` (ver [¿Cómo subo una imagen?](#cómo-subo-una-imagen-para-usarla-en-un-blog-o-en-el-perfil)).

### ¿Cómo pongo «escribiendo...» o aparezco en línea?

```python
await client.typing(chat_id, com_id)
await client.stop_typing(chat_id, com_id)
await client.online(com_id)
```

## Escuchar y responder

### ¿Cómo hago que el bot conteste a un comando?

Para crear un comando (que el bot conteste o responda a `!algo`):

```python
@client.command(["!hola", "!saludo"])
async def hola(event):
    await event.sub_client.send_message(event.message.chatId, f"¡Hola, {event.message.author.nickname}!")
```

A la función le llega el mensaje sin el comando: con `!di hola`, `event.message.content` es `"hola"`.

### ¿Cómo leo todos los mensajes que llegan?

Para leer o escuchar los mensajes de los chats:

```python
from zarpa.objects.args import wsEvent

@client.event(wsEvent.on_text_message)
async def al_recibir(event):
    print(event.message.author.nickname, ":", event.message.content)
```

Todos los eventos, con lo que trae cada uno: [Eventos y comandos](eventos.md).

### ¿Cómo doy la bienvenida a quien entra en un chat?

Para dar la bienvenida (saludar) a quien entra o se une a un chat:

```python
@client.event(wsEvent.on_group_member_join)
async def bienvenida(event):
    if event.message.author.userId != client.me.auid:
        await event.sub_client.send_message(event.message.chatId, f"¡Bienvenido, {event.message.author.nickname}!")
```

### ¿Cómo hago que el bot no se conteste a sí mismo?

Con un middleware que corta sus propios mensajes:

```python
@client.middleware(wsEvent.on_text_message)
async def no_a_mi_mismo(event):
    return event.message.author.userId != client.me.auid
```

### ¿Cómo sé quién borró un mensaje?

Escucha `on_delete_message` (lo borró su autor) y `on_text_message_removed_by_admin` (el staff).

### ¿Cómo reparto el bot en varios archivos?

Con un `Router` por archivo y `client.add_routers(...)`: [Routers](eventos.md#routers-el-bot-en-varios-archivos).

### ¿Cómo guardo datos entre un mensaje y otro?

`client.state` es un diccionario seguro, con caducidad opcional:

```python
await client.state.set("ultimo", chat_id, ttl=60)
ultimo = await client.state.get("ultimo")
```

## Monedas y tienda

### ¿Cómo dono monedas?

Dar monedas (una propina o donación) a un blog, una wiki o un chat:

```python
await sub.tip_blog(blog_id, 10)
await sub.tip_wiki(wiki_id, 10)
await sub.tip_chat(chat_id, 10)                    #van al anfitrión, de 1 a 500
await client.tip_global_blog(blog_id, 10)          #un blog global
```

Quién ha donado: `get_blog_tippers`, `get_wiki_tippers` y `get_chat_tippers`. AltAmino deja 5
propinas por minuto.

### ¿Cuántas monedas tengo?

Para ver las monedas (la cartera, el saldo) de la cuenta:

```python
cartera = await client.get_wallet_info()
print(cartera.totalCoins)
historial = await client.get_coin_history()
```

### ¿Cómo compro en la tienda?

Mira lo que hay con `get_store_items()` (global) o `sub.get_community_store_items()` y compra con
`buy_global_store_item(objectId, objectType)` o `sub.buy_store_item(objectId, objectType)`. Gasta
monedas de verdad.

## Blogs y perfil

### ¿Cómo publico un blog?

Para publicar (crear, escribir) un blog:

```python
await sub.post_blog("Título", "[C]Texto centrado\n[B]En negrita")
```

Con imágenes, una encuesta o un quiz: `post_blog(titulo, texto, images=[...])`, `create_poll` y
`create_quiz`.

### ¿Cómo subo una imagen para usarla en un blog o en el perfil?

Para subir una imagen o una foto y tener su enlace:

```python
with open("portada.jpg", "rb") as f:
    media = await client.upload_media(f)
enlace = media.mediaValue
await sub.post_blog("Con foto", "Mira", images=[enlace])
```

### ¿Cómo comento o doy «me gusta» a un blog?

Para comentar o dar «me gusta» (like) a un blog:

```python
await sub.comment_on_blog(blog_id, "¡Muy bueno!")
await sub.like_blog(blog_id)
```

### ¿Cómo cambio el nombre, la foto o la biografía del bot?

Para cambiar o editar el perfil: el nombre (apodo), la foto (avatar), la biografía o el fondo:

```python
await sub.edit_profile(nickname="Bigotes", icon=enlace_de_la_foto, content="Soy un bot")
```

El color del nombre y los efectos del perfil: `set_name_color(["#FF8A3D"])` y `set_profile_effect(...)`.

### ¿Cómo sigo a alguien o veo su perfil?

Para seguir a alguien o ver su perfil (nivel, reputación):

```python
perfil = await sub.get_user_info(user_id)
print(perfil.nickname, perfil.level, perfil.reputation)
await sub.follow(user_id)
```

### ¿Cómo busco a un usuario por su nombre?

Para buscar a un usuario o miembro por su nombre:

```python
for usuario in await sub.search_users("Alex"):
    print(usuario.nickname, usuario.userId)
```

## Moderar (staff)

### ¿Cómo expulso a alguien de un chat?

Para expulsar (echar, sacar) a alguien de un chat:

```python
await sub.kick(user_id, chat_id)                       #puede volver
await sub.kick(user_id, chat_id, allowRejoin=False)    #no puede volver
```

Hace falta ser anfitrión o coanfitrión del chat.

### ¿Cómo baneo, aviso o sanciono a alguien?

Para banear (vetar), avisar (advertir) o sancionar (strike, silenciar un tiempo) a alguien:

```python
await sub.warn(user_id, "Primer aviso: sin spam")
await sub.strike(user_id, reason="Spam")      #aviso y solo lectura un tiempo
await sub.ban_user(user_id)                    #fuera de la comunidad
await sub.unban_user(user_id)
```

Son de curadores y líderes.

### ¿Cómo oculto un blog, un chat o un perfil?

Para ocultar (esconder, desactivar) un blog, un chat o un perfil:

```python
await sub.hide(blogId=blog_id, reason="Contenido no permitido")
await sub.unhide(blogId=blog_id)
```

### ¿Cómo destaco un blog o un chat?

Para destacar un blog, un chat o a alguien (ponerlo en destacados):

```python
from zarpa.objects.args import FeatureDays

await sub.feature(FeatureDays.ONE_DAY, blogId=blog_id)
await sub.unfeature(blogId=blog_id)
```

### ¿Cómo pongo un chat en solo lectura?

Para poner un chat en solo lectura (cerrarlo, silenciarlo para todos):

```python
await sub.set_view_only(chat_id, True)
```

### ¿Cómo veo los reportes y el historial de moderación?

`get_reports_page()`, `resolve_reports(object_id)` y `moderation_history(userId=user_id)`.

## Errores

### ¿Por qué me pide verificar la cuenta?

Casi siempre porque el Device ID cambia en cada arranque. Usa siempre el mismo. Si pasa al mandar
muchas cosas seguidas, es el límite de peticiones: [Límite de peticiones](errores.md#límite-de-peticiones).

### ¿Cómo capturo un error?

Para capturar un error (una excepción) y que el bot siga:

```python
from zarpa import exceptions

try:
    await sub.send_message(chat_id, "Hola")
except exceptions.AccessDenied:
    print("Sin permiso")
except exceptions.AminoError as error:
    print("AltAmino dijo:", error)
```

Todas las excepciones y qué significan: [Errores](errores.md).

### ¿Qué hago si me sale `RateLimited`?

Para y espera dos minutos: cada petición nueva vuelve a empezar la cuenta. zarpa ya va despacio
solo para que no pase.

## Más

### ¿Puedo usarlo sin `async`?

Sí, con `Client` en vez de `AsyncClient`: las mismas funciones sin `await`. Ver
[Asíncrono o síncrono](clientes.md#asíncrono-o-síncrono).

### ¿Cómo veo lo que hace zarpa por dentro?

```python
import zarpa
from zarpa.utils import loglevel

zarpa.set_log_level(loglevel.DEBUG)
```

Más en [Registro](registro.md).

### ¿Hay bots de ejemplo?

Sí, en [`ejemplos/`](../ejemplos): moderación, un juego, encuestas y música en la sala de proyección.

---

<div align="center">

[← Empezar](empezar.md) · [Índice](README.md) · [Clientes →](clientes.md)

</div>
