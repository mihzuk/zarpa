# Eventos y comandos

Con el websocket activado (`socket_enable=True`, por defecto), zarpa recibe en tiempo real lo
que pasa en los chats y avisa a las funciones que registres.

## Escuchar un evento

```python
from zarpa.objects.args import wsEvent


@client.event(wsEvent.on_text_message)
async def al_recibir(event):
    mensaje = event.message
    print(mensaje.author.nickname, "dijo", mensaje.content, "en", mensaje.chatId)
```

Una misma función puede registrarse para varios eventos, y un evento puede tener varias funciones.

### Los eventos más usados

| Evento | Cuándo |
|---|---|
| `on_text_message` | Un mensaje de texto. |
| `on_image_message`, `on_voice_message`, `on_sticker_message` | Imagen, nota de voz, sticker. |
| `on_delete_message` | Alguien borró su mensaje. |
| `on_text_message_removed_by_admin`, `on_chat_removed_message` | El staff quitó un mensaje. |
| `on_group_member_join`, `on_group_member_leave` | Alguien entra o sale de un chat. |
| `on_chat_invite` | Invitan a la cuenta a un chat. |
| `on_message_notification` | Aviso de un mensaje nuevo (también de chats que no se están mirando). |
| `typing_start`, `typing_end`, `recording_start`, `recording_end` | Alguien escribe o graba una nota de voz. |
| `on_screen_room_start`, `on_voice_chat_start`... | Salas de proyección y llamadas. |
| `ANY` | Todos los eventos. |

La lista completa está en `wsEvent.ALL`; el editor la autocompleta al escribir `wsEvent.`.

### Qué trae `event`

- `event.message`: el mensaje (`content`, `chatId`, `messageId`, `type`, `author`...).
- `event.message.author`: quien lo mandó (`userId`, `nickname`, `role`, `level`, `icon`...).
- `event.comId`: la comunidad.
- `event.sub_client`: el cliente de esa comunidad, para responder.
- `event.payload`: el contenido de las notificaciones.
- `event.data`: el evento tal cual llegó, por si necesitas algo que no tenga atributo.

## Comandos

`client.command([...])` registra una función para los mensajes que empiezan por alguno de esos
textos (sin distinguir mayúsculas). A la función le llega el mensaje **sin el comando**:

```python
@client.command(["!di", "!decir"])
async def decir(event):
    #«!di hola a todos» → event.message.content == "hola a todos"
    await event.sub_client.send_message(event.message.chatId, event.message.content or "¿Qué digo?")
```

## Middlewares

Se ejecutan antes que los manejadores. Si uno devuelve `False`, el evento se para ahí:

```python
@client.middleware(wsEvent.on_text_message)
async def ignorar_mis_mensajes(event):
    return event.message.author.userId != client.me.auid
```

Sin tipo (`@client.middleware()`) se aplica a todos los eventos.

## Errores

Si un manejador lanza una excepción, zarpa la registra y sigue con los demás eventos. Para
tratarla tú:

```python
@client.error_handler()
async def al_fallar(error, event):
    print("Falló con", event.message.content, ":", error)
```

## Routers: el bot en varios archivos

Un `Router` agrupa manejadores y comandos; luego se añaden al cliente:

```python
#juegos.py
from zarpa.ws._async.router import AsyncRouter

router = AsyncRouter()


@router.command(["!dado"])
async def dado(event):
    ...

#main.py
from juegos import router as juegos

client.add_routers(juegos)
```

## Acciones en tiempo real

Además de escuchar, el websocket sirve para mostrar acciones:

```python
await client.typing(chat_id, com_id)        #«escribiendo...»
await client.stop_typing(chat_id, com_id)
await client.recording(chat_id, com_id)     #«grabando audio...»
await client.stop_recording(chat_id, com_id)
await client.online(com_id)                 #aparecer en línea en la comunidad
```

Y las salas de proyección: `start_screening_room`, `set_screening_playlist`, `join_live_chat`,
`leave_live_chat`.

Siguiente: [Funciones](funciones.md).
