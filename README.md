<p align="center">
  <a href="https://github.com/mihzuk/zarpa">
    <img src="https://raw.githubusercontent.com/mihzuk/zarpa/main/docs/imagenes/zarpa.png" width="132" alt="zarpa">
  </a>
</p>

<h1 align="center">zarpa</h1>

<p align="center">
  <b>La librería de Python para crear bots de <a href="https://altamino.top/">AltAmino</a>.</b><br>
  <sub>Asíncrona y síncrona · chat en tiempo real · todas las rutas de AltAmino · probada en vivo</sub>
</p>

<p align="center">
  <a href="https://github.com/mihzuk/zarpa/actions/workflows/pruebas.yml"><img src="https://img.shields.io/github/actions/workflow/status/mihzuk/zarpa/pruebas.yml?branch=main&style=flat-square&label=pruebas&color=7E1F33" alt="Pruebas"></a>
  <img src="https://img.shields.io/badge/cobertura-100%25-7E1F33?style=flat-square" alt="Cobertura 100 %">
  <a href="https://pypi.org/project/zarpa/"><img src="https://img.shields.io/pypi/v/zarpa?style=flat-square&color=7E1F33&label=PyPI" alt="PyPI"></a>
  <a href="https://pypi.org/project/zarpa/"><img src="https://img.shields.io/pypi/pyversions/zarpa?style=flat-square&color=7E1F33&label=python" alt="Python"></a>
  <img src="https://img.shields.io/badge/tipos-mypy-7E1F33?style=flat-square" alt="Tipos: mypy">
  <a href="https://github.com/mihzuk/zarpa/blob/main/LICENSE"><img src="https://img.shields.io/badge/licencia-MIT-7E1F33?style=flat-square" alt="Licencia MIT"></a>
</p>

<p align="center">
  <a href="https://github.com/mihzuk/zarpa/blob/main/docs/primer-bot.md"><b>Tu primer bot</b></a> ·
  <a href="https://mihzuk.github.io/zarpa/"><b>Documentación</b></a> ·
  <a href="https://github.com/mihzuk/zarpa/blob/main/docs/funciones.md"><b>Funciones</b></a> ·
  <a href="https://github.com/mihzuk/zarpa/tree/main/ejemplos"><b>Ejemplos</b></a> ·
  <a href="https://github.com/mihzuk/zarpa/blob/main/CHANGELOG.md"><b>Novedades</b></a>
</p>

---

zarpa inicia sesión, firma las peticiones, escucha el chat por websocket y te da **todas las
funciones de AltAmino** con nombres claros: chats, blogs, wikis, comunidades, moderación, salas de
proyección y lo que solo trae la app de AltAmino (cosméticos, personajes de rol, notas de perfil...).
Tú solo dices qué tiene que hacer el bot.

## Instalación

```bash
pip install zarpa
```

Necesita **Python 3.11** o más nuevo. ¿Tu equipo no llega a AltAmino? `python -m zarpa diagnostico`
comprueba el DNS, la conexión segura, la API y el websocket paso a paso.

## Un bot en 15 líneas

```python
import asyncio

from zarpa import AsyncClient
from zarpa.objects.args import wsEvent

#guarda el Device ID la primera vez y úsalo siempre: así AltAmino reconoce al bot
client = AsyncClient(deviceId="TU_DEVICE_ID")


@client.event(wsEvent.on_text_message)
async def al_recibir(event):
    if event.message.content == "!hola":
        await event.sub_client.send_message(event.message.chatId, "¡Hola! ᓚᘏᗢ")


async def main():
    await client.login("correo@ejemplo.com", "contraseña")
    await client.socket_wait()


asyncio.run(main())
```

> **🔒 Las credenciales, fuera del código.** Nunca escribas el correo ni la contraseña en el código
> que subas: léelos de variables de entorno o de un archivo `.env` que no esté en el repositorio.
> [Tu primer bot en 5 minutos](https://github.com/mihzuk/zarpa/blob/main/docs/primer-bot.md) lo
> explica paso a paso.

## Qué trae

| Área | Qué puedes hacer |
|---|---|
| 💬 **Chat** | Texto, imágenes, notas de voz, stickers, menciones, respuestas, reacciones, historial, miembros, coanfitriones, solo lectura y mensajes de ver una vez. |
| ⚡ **Tiempo real** | Websocket que se reconecta solo, eventos (`wsEvent`), comandos, middlewares y routers para repartir el bot en varios archivos. |
| 📝 **Publicaciones** | Blogs, wikis, quizzes y encuestas: leer, publicar con imágenes, editar, destacar, comentar y dar propinas. |
| 🏘️ **Comunidades** | Miembros, rankings, muros, check-in y lotería, tienda, clubs de fans y avisos del staff. |
| 🛡️ **Moderación** | Borrar con motivo, ocultar, destacar, expulsar, avisar, títulos, historial del staff y gestión de la comunidad (ACM). |
| 🎭 **Lo de la app de AltAmino** | Color del nombre y efectos de perfil, insignias, personajes de rol y modo RPG, notas de perfil y check-in de todas las comunidades. |
| 🎬 **Salas en directo** | Llamadas de voz y vídeo y sala de proyección: entrar, presentar o mirar, la cola para pedir la palabra, la lista de vídeos de YouTube y los avisos de la sala. El audio y el vídeo no pasan por zarpa ([ver abajo](#salas-de-voz-vídeo-y-proyección)). |
| 🧰 **Para el día a día** | Límite de peticiones automático, paginación (`paginate`), proxys HTTP y SOCKS, errores que dicen qué hacer y registro sin contraseñas ni sesiones. |
| 🔷 **Tipos** | Marcada con `py.typed`: el editor y mypy conocen todo lo que devuelve. |

## Salas de voz, vídeo y proyección

En AltAmino, cada chat puede abrir una sala en directo: una **llamada de voz**, una **llamada de
vídeo** o una **sala de proyección** para ver vídeos de YouTube juntos. Funcionan en dos partes:

- **Quién está y qué pasa** va por el websocket de AltAmino. Por ejemplo, quién está en la sala y
  quién presenta, la cola para pedir la palabra o la lista de vídeos. **Esto lo hace zarpa.**
- **El audio y el vídeo** salen del móvil de quien presenta y llegan a los demás por
  [Agora](https://www.agora.io/), un servicio aparte. En la sala de proyección es igual: el móvil del
  presentador reproduce el vídeo y lo transmite. **Esto zarpa no lo hace.**

```python
#abrir la sala de proyección de un chat y poner una lista de vídeos
await client.start_screening_room(chat_id, com_id)
await client.set_screening_playlist(chat_id, com_id, [("dQw4w9WgXcQ", "Un vídeo")])

#quién está en la sala, y dar la palabra a quien la pide
await client.get_live_users(chat_id, com_id)
await client.approve_speaker(chat_id, com_id, user_id)
```

| Qué | Funciones |
|---|---|
| Entrar y salir | `join_live_chat` (presentar o, con `as_viewer=True`, mirar), `leave_live_chat` |
| Sala de proyección | `start_screening_room`, `set_screening_playlist` (vídeos, el que suena, pausa) |
| Gente y turnos | `get_live_users`, `request_to_speak`, `approve_speaker`, `reject_speaker`, `clear_speak_requests`, `remove_presenter` |
| El canal de Agora | `fetch_live_channel` (su nombre y su token, para quien quiera transmitir por su cuenta) |
| Avisos | `on_voice_chat_start`, `on_video_chat_start`, `on_screen_room_start`, `live_users`, `speak_requests`, `screening_playlist`... ([Eventos](https://github.com/mihzuk/zarpa/blob/main/docs/eventos.md#salas-en-directo-y-chats-abiertos)) |

> [!WARNING]
> **Hoy las salas no transmiten en AltAmino, tampoco desde la app.** El servidor de AltAmino firma
> el canal de Agora con un App ID distinto del que usa su app, así que el audio y el vídeo de quien
> presenta no le llegan a nadie: las llamadas se quedan mudas y la sala de proyección se queda
> «cargando» para todos menos para el presentador. Solo lo puede arreglar el equipo de AltAmino. Lo
> seguimos en [zarpa#54](https://github.com/mihzuk/zarpa/issues/54).
>
> Además, un bot que abre la sala de proyección y pone la lista no reproduce el vídeo: aunque
> AltAmino lo arregle, los demás solo lo verán si alguien lo transmite por Agora.

## Hecha para durar

- **Todas las rutas de AltAmino que un bot puede usar** (446 de 446), comprobadas contra el código
  de su servidor y su app con [`herramientas/cobertura.py`](https://github.com/mihzuk/zarpa/blob/main/herramientas/cobertura.py).
- **Pruebas en cada línea**: el 100 % del código pasa por las pruebas, en Python 3.11 a 3.14 y en
  Windows y Linux. Las funciones nuevas se prueban además en vivo contra AltAmino.
- **Versiones con calma**: changelog automático y una [política de estabilidad](https://github.com/mihzuk/zarpa/blob/main/docs/estabilidad.md)
  que avisa antes de quitar nada.

## Documentación

También en la web, con buscador y la referencia de todas las funciones: **[mihzuk.github.io/zarpa](https://mihzuk.github.io/zarpa/)** (y en inglés: [/en](https://mihzuk.github.io/zarpa/en/)).

| Página | Para qué |
|---|---|
| 🚀 [Tu primer bot en 5 minutos](https://github.com/mihzuk/zarpa/blob/main/docs/primer-bot.md) | De cero a un bot que contesta. |
| 📦 [Empezar](https://github.com/mihzuk/zarpa/blob/main/docs/empezar.md) | Instalar, el Device ID e iniciar sesión. |
| ❓ [¿Cómo hago...?](https://github.com/mihzuk/zarpa/blob/main/docs/preguntas.md) | Las preguntas de siempre con su código: conectar, mensajes, donar, moderar... |
| 🧭 [Clientes](https://github.com/mihzuk/zarpa/blob/main/docs/clientes.md) | El de la cuenta y el de cada comunidad, asíncrono o síncrono. |
| ⚡ [Eventos y comandos](https://github.com/mihzuk/zarpa/blob/main/docs/eventos.md) | El chat en tiempo real, comandos, middlewares y routers. |
| 📚 [Funciones](https://github.com/mihzuk/zarpa/blob/main/docs/funciones.md) | Todo lo que se puede pedir a AltAmino, por temas. |
| 🩺 [Errores](https://github.com/mihzuk/zarpa/blob/main/docs/errores.md) · [Proxys](https://github.com/mihzuk/zarpa/blob/main/docs/proxys.md) · [Registro](https://github.com/mihzuk/zarpa/blob/main/docs/registro.md) | Qué falla y cómo verlo. |

## También para Anarchy

[Anarchy](https://anarchyapps.org) es otra app de comunidades con una API oficial para bots. zarpa
la trae aparte, en `zarpa.anarchy`: mensajes con botones, fotos y embeds, comandos, el perfil del
bot, las salas en vivo y el webhook firmado. Sin servidor: el bot consulta sus eventos.

```python
from zarpa.anarchy import AnarchyBot

bot = AnarchyBot(os.environ["ANARCHY_BOT_TOKEN"])

@bot.command("ping")
async def ping(event):
    await bot.send(event.thread_id, "pong", reply_to=event.message_id)

asyncio.run(bot.run())
```

La guía está en [Bots de Anarchy](https://github.com/mihzuk/zarpa/blob/main/docs/anarchy.md).

## Viene de altamino.py

zarpa nace del fork de [altamino.py](https://github.com/altamino/altamino.py) de **alx0rr**, que
dejó de mantenerse. Conserva su historial y su licencia. Para pasarte, cambia los imports:
`from altamino import ...` pasa a `from zarpa import ...` (las dos pueden convivir). Además:

- Importarla no hace peticiones a internet (antes consultaba PyPI en cada `import`).
- Muchas más funciones, todas con tipos y probadas.
- Pruebas automáticas, versiones con changelog y comprobaciones de seguridad en cada cambio.

Es la librería con la que funciona [Bigotes](https://github.com/mihzuk/bigotes-bot).

## Contribuir

Las ideas, los avisos de errores y los pull requests son bienvenidos.
[CONTRIBUTING.md](https://github.com/mihzuk/zarpa/blob/main/CONTRIBUTING.md) explica cómo montarla
en local, cómo escribir los commits y cómo pasar las pruebas.

## Licencia

[MIT](https://github.com/mihzuk/zarpa/blob/main/LICENSE). zarpa se basa en altamino.py de
**alx0rr** (MIT, 2025): su aviso de copyright se conserva en la licencia.

<p align="center"><sub>zarpa no es un proyecto oficial de AltAmino ni de Anarchy.</sub></p>
