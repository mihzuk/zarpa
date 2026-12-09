<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › Anarchy</sub>

# Bots de Anarchy

[Anarchy](https://anarchyapps.org) es otra app de comunidades, parecida a AltAmino, que tiene una
**API oficial para bots**. zarpa la trae en `zarpa.anarchy`: el mismo `pip install zarpa`, otra
plataforma.

> [!IMPORTANT]
> Anarchy **no es AltAmino**: el resto de esta documentación (`AsyncClient`, `SubClient`, el
> websocket) es de AltAmino y no sirve en Anarchy. Para Anarchy se usa solo `zarpa.anarchy`.

En AltAmino el bot es una cuenta normal que inicia sesión con correo y contraseña. En Anarchy el bot
es una **cuenta especial con la insignia BOT** y un token: no inicia sesión, no tiene Device ID ni
websocket, y solo puede lo que su API permite.

| | AltAmino (`zarpa`) | Anarchy (`zarpa.anarchy`) |
|---|---|---|
| La cuenta | Una cuenta normal (correo y contraseña) | Un bot con insignia BOT y token `anb_…` |
| Recibir mensajes | Websocket | Consulta con espera larga (`GET /events`) o webhook firmado |
| Dónde está | Donde entre la cuenta | Solo en los chats públicos donde un líder lo agregó |
| Privados y grupos | Sí | No |
| Historial y miembros | Sí | No: solo lo que le llega como evento |
| Botones | No | Hasta 5 por mensaje |
| Fotos y embeds | Fotos | Fotos y tarjetas (embeds) |
| Moderar | Sí (con permisos) | No: no borra, silencia ni expulsa a nadie |
| Salas de voz | Sí | Solo el bot de comunidad, y solo para poner audio |

## Los dos tipos de bot

- **De desarrollador**: lo registras en la app, en *Ajustes › Desarrolladores* (hasta 3 por cuenta,
  mayor de edad). Un líder de una comunidad lo agrega a un chat público (hasta 5 bots por chat) y
  recibe **todos los textos** de las personas en esos chats.
- **De comunidad**: uno por comunidad; lo crea el Agente en *ACM › Bot de la comunidad*. Además
  entra a las **salas de voz y video en vivo** y pone audio. Por defecto solo recibe lo que va
  dirigido a él (comandos, menciones y respuestas a sus mensajes); leer todo el chat es un permiso
  aparte que da el Agente.

## Tu primer bot de Anarchy

1. En la app: *Ajustes › Desarrolladores*, crea el bot. El token (`anb_…`) se muestra **una sola
   vez**: guárdalo. Deja el webhook vacío: así el bot consulta sus eventos y no necesita servidor.
2. Crea una comunidad con un chat público (eres su líder) y agrega el bot con su `botId`.
3. Guarda el token en una variable de entorno (`ANARCHY_BOT_TOKEN`) y ejecuta:

```python
import asyncio, os
from zarpa.anarchy import AnarchyBot, Button

bot = AnarchyBot(os.environ["ANARCHY_BOT_TOKEN"], cursor_file="cursor.txt")

@bot.command("ping")
async def ping(event):
    await bot.send(event.thread_id, "pong", reply_to=event.message_id,
                   buttons=[Button("otra", "Otra vez")])

@bot.on("interaction")
async def toque(event):
    if event.button_id == "otra":
        await bot.send(event.thread_id, f"pong, {event.user.nickname}")
        await bot.edit(event.thread_id, event.message_id, remove_buttons=True)

asyncio.run(bot.run())
```

`run()` comprueba el token (`GET /me`), consulta los eventos con espera larga y llama a tus
funciones. Con `cursor_file` guarda por dónde va: al reiniciar no se pierde ni se repite nada.

> [!TIP]
> El ejemplo completo, con votaciones que se cierran solo por el staff, está en
> [`ejemplos/anarchy_votacion.py`](../ejemplos/anarchy_votacion.py).

## Eventos

`@bot.on("tipo")` escucha un tipo de evento (sin tipo, todos) y `@bot.command("nombre")` un comando.
El servidor ya parte el comando con el prefijo del bot (`!` por defecto): `!play lofi` llega como
`event.command.name == "play"` y `event.command.text == "lofi"`.

| Tipo | Cuándo | Lo que trae |
|---|---|---|
| `message` | Un texto nuevo de una persona | `message` (con `author`), `trigger`, `command` |
| `message.edited` | Una persona editó un texto | Lo mismo; los comandos no se ejecutan otra vez |
| `message.deleted` | Se borró un mensaje (bots que leen todo) | `message_id`: borra tu copia |
| `interaction` | Alguien tocó un botón del bot | `message_id`, `button_id`, `label`, `user` |
| `thread.added` / `thread.removed` | Agregaron o sacaron el bot de un chat | `thread_title` |
| `room.join` / `room.leave` / `room.speaker` | Movimiento en la sala en vivo (comunidad) | `user`, `speaker` |
| `room.ready` / `room.kicked` / `room.end` | El bot ya puede sonar / lo sacaron / terminó | `retry_after` |
| `ping` | La prueba del webhook (`test_event()`) | Nada más |

Puede haber tipos y campos nuevos: zarpa no falla con ellos y los deja en `event.raw`.

`author.role` es el rol en la comunidad (`100` Agente, `101` líder, `102` curador) y
`author.is_staff` dice si es alguno de los tres. `@bot.command("anuncio", staff_only=True)` solo
responde al staff. Un toque de botón **no** trae el rol de quien lo tocó.

## Mandar mensajes

| Función | Qué hace |
|---|---|
| `send(thread_id, texto, buttons=, reply_to=)` | Un texto de 1 a 2000 caracteres, con hasta 5 botones y una cita. |
| `send_photo(thread_id, imagen)` | Una foto sola (los bytes se suben primero, o un `media.url`). |
| `send_embed(thread_id, Embed(...), content=, buttons=)` | Una tarjeta con título, descripción, campos, color e imagen. |
| `upload_image(bytes)` | Sube una imagen (PNG, JPEG, WebP o GIF de hasta 512 KB) y devuelve su URL. |
| `edit(thread_id, message_id, content=, remove_buttons=)` | Edita el texto (15 minutos) o quita botones (siempre). |
| `delete(thread_id, message_id)` | Borra un mensaje del bot. |
| `message(thread_id, message_id)` | Lee un mensaje que el bot puede ver. |

Los botones solo se quitan, nunca se agregan ni se cambian: para botones nuevos, manda otro mensaje.
Cada envío lleva una `Idempotency-Key`, la misma en cada reintento, así que un reintento no publica
dos veces.

```python
from zarpa.anarchy import Embed, EmbedField

await bot.send_embed(thread_id, Embed(
    title="Partida terminada", description="Ganó Ana en la ronda final.", color="#7E1F33",
    fields=[EmbedField("Puntos", "12", inline=True), EmbedField("Racha", "3", inline=True)],
    image=open("podio.png", "rb").read()), content="Resultado:")
```

## El perfil

`update_profile(name=, status=, command_prefix=, bio=, accent_color=, ...)` cambia el nombre, el
estado que se ve sobre su asiento, el prefijo de comandos y la bio (con `[B]`, `[C]`, `[IMG=refId]`).
`set_icon(bytes)`, `set_cover(bytes)` y `add_gallery_image(bytes)` cambian la foto, la portada y la
galería; `get_profile()` lo lee. La marca BOT no se quita y nada puede hacerse pasar por el staff.

## Salas en vivo (bot de comunidad)

`live_rooms()` lista las salas, `join_room(thread_id)` da un permiso de LiveKit de 60 s (`url` y
`token`) y `leave_room(thread_id)` sale. Conéctate con un SDK de LiveKit (por ejemplo `livekit` para
Python) y publica tu audio cuando llegue `room.ready`. El bot no oye a nadie; si el anfitrión lo saca
llega `room.kicked` y no puede volver a esa sala en 30 minutos.

## Con webhook

Si configuras un webhook, Anarchy manda cada evento por POST y la consulta deja de funcionar
(`webhook_mode`). Verifica cada entrega con el cuerpo **crudo** y pásala a tus funciones:

```python
from zarpa.anarchy import verify_webhook

evento = verify_webhook(cuerpo_crudo, cabeceras, os.environ["ANARCHY_WEBHOOK_SECRET"])
if evento is None:
    ...  #responde 401
else:
    ...  #responde 2xx en menos de 5 s y después: await bot.dispatch(evento)
```

Un mismo evento puede llegar más de una vez: descarta los repetidos por `evento.event_id`.

## Límites y errores

Cada error es un `AnarchyError` con `error` (la causa estable: `not_in_chat`, `rate_limited`,
`edit_window_closed`...), `status`, `message`, `field` y `retry_after`. zarpa reintenta sola los
`429` y `503` esperando lo que dice `Retry-After`, y los cortes de red.

| Límite | Valor |
|---|---|
| Mensajes por bot | 5 seguidos, 1 por segundo, 300 por hora |
| Mensajes, ediciones y borrados por chat | 3 seguidos, 1 cada 2 s, 60 cada 10 minutos |
| Imágenes para el chat | 1 cada 6 s, 100 por hora, 512 KB cada una |
| `GET /me` y lecturas | 1 por segundo, 1200 por hora: pídelo al arrancar, no en un bucle |
| Cola de eventos | 24 h y 1000 eventos; deja de llenarse si no consultas en 24 h |

> [!WARNING]
> El texto del chat no es de confianza: nunca descargues una URL que escribió una persona, ni la
> pases a una consola o a SQL. El token es una contraseña: en una variable de entorno, nunca en el
> repositorio.

La referencia completa de la API está en la documentación oficial de Anarchy:
<https://api.anarchyapps.org/developers/bots>.

---

<div align="center">

[Índice](README.md) · [Funciones de AltAmino →](funciones.md)

</div>
