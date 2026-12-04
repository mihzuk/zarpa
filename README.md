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
  <a href="https://github.com/mihzuk/zarpa/blob/main/docs/README.md"><b>Documentación</b></a> ·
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
| 🎬 **Salas** | Sala de proyección con lista de vídeos de YouTube sincronizada. |
| 🧰 **Para el día a día** | Límite de peticiones automático, paginación (`paginate`), proxys HTTP y SOCKS, errores que dicen qué hacer y registro sin contraseñas ni sesiones. |
| 🔷 **Tipos** | Marcada con `py.typed`: el editor y mypy conocen todo lo que devuelve. |

## Hecha para durar

- **Todas las rutas de AltAmino que un bot puede usar** (446 de 446), comprobadas contra el código
  de su servidor y su app con [`herramientas/cobertura.py`](https://github.com/mihzuk/zarpa/blob/main/herramientas/cobertura.py).
- **Pruebas en cada línea**: el 100 % del código pasa por las pruebas, en Python 3.11 a 3.14 y en
  Windows y Linux. Las funciones nuevas se prueban además en vivo contra AltAmino.
- **Versiones con calma**: changelog automático y una [política de estabilidad](https://github.com/mihzuk/zarpa/blob/main/docs/estabilidad.md)
  que avisa antes de quitar nada.

## Documentación

| Página | Para qué |
|---|---|
| 🚀 [Tu primer bot en 5 minutos](https://github.com/mihzuk/zarpa/blob/main/docs/primer-bot.md) | De cero a un bot que contesta. |
| 📦 [Empezar](https://github.com/mihzuk/zarpa/blob/main/docs/empezar.md) | Instalar, el Device ID e iniciar sesión. |
| 🧭 [Clientes](https://github.com/mihzuk/zarpa/blob/main/docs/clientes.md) | El de la cuenta y el de cada comunidad, asíncrono o síncrono. |
| ⚡ [Eventos y comandos](https://github.com/mihzuk/zarpa/blob/main/docs/eventos.md) | El chat en tiempo real, comandos, middlewares y routers. |
| 📚 [Funciones](https://github.com/mihzuk/zarpa/blob/main/docs/funciones.md) | Todo lo que se puede pedir a AltAmino, por temas. |
| 🩺 [Errores](https://github.com/mihzuk/zarpa/blob/main/docs/errores.md) · [Proxys](https://github.com/mihzuk/zarpa/blob/main/docs/proxys.md) · [Registro](https://github.com/mihzuk/zarpa/blob/main/docs/registro.md) | Qué falla y cómo verlo. |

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

<p align="center"><sub>zarpa no es un proyecto oficial de AltAmino.</sub></p>
