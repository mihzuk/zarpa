<p align="center">
  <a href="../../README.md"><img src="../imagenes/zarpa.svg" width="96" alt="zarpa"></a>
</p>

<h1 align="center">zarpa documentation</h1>

<p align="center">
  <sub>Everything your AltAmino bot needs to talk, listen and moderate.</sub>
</p>

<p align="center">
  <sub>🌐 English · <a href="../README.md">Español</a></sub>
</p>

zarpa is a **Python library for building AltAmino bots**. Install it with `pip install zarpa`
and it takes care of talking to the AltAmino API (logging in, signing the requests, the
websocket) so your bot only has to say what to do.

## 🧭 Where to start

| | Page | What you'll learn |
|:-:|---|---|
| 🚀 | [Your first bot in 5 minutes](primer-bot.md) | From zero to a bot that answers. |
| 1 | [Getting started](empezar.md) | Installing it, the Device ID, logging in and your first bot. |
| ❓ | [How do I...?](preguntas.md) | The usual questions (connecting, sending messages, donating, moderating...) with their code. |
| 2 | [Clients](clientes.md) | The global client and the one for each community, async or sync. |
| 3 | [Events and commands](eventos.md) | Listening to the chat in real time, commands, middlewares and errors. |
| 4 | [Functions](funciones.md) | Everything you can ask AltAmino for, by topic. |
| 5 | [Errors](errores.md) | Which exceptions it raises and how to catch them. |
| 6 | [Proxies](proxys.md) | HTTP and SOCKS, one or several. |
| 7 | [Logging](registro.md) | Seeing what zarpa does inside. |
| 8 | [Stability and versions](estabilidad.md) | What can change between versions and how you're told. |

## 🧪 Examples

The [`ejemplos/`](../../ejemplos) folder has complete bots, ready to copy (their code and
messages are in Spanish):

| Example | What it does |
|---|---|
| [`eco.py`](../../ejemplos/eco.py) | Repeats what it's told. |
| [`comandos.py`](../../ejemplos/comandos.py) | Prefixed commands, a middleware and an error handler. |
| [`bienvenidas.py`](../../ejemplos/bienvenidas.py) | Greets whoever joins a chat. |
| [`blog_con_imagen.py`](../../ejemplos/blog_con_imagen.py) | Uploads an image and posts a blog with it. |
| [`moderacion.py`](../../ejemplos/moderacion.py) | Deletes banned words and links, warns and kicks on the third strike. |
| [`adivina.py`](../../ejemplos/adivina.py) | A guess-the-number game, one round per chat. |
| [`encuesta.py`](../../ejemplos/encuesta.py) | `!encuesta Question \| a \| b` posts a poll. |
| [`musica.py`](../../ejemplos/musica.py) | YouTube music in a chat's screening room. |

## 🟣 Also for Anarchy

[Anarchy](https://anarchyapps.org) is another community app with an official bot API. zarpa ships
it separately, as `zarpa.anarchy`: messages with buttons, photos, embeds, the bot profile and live
rooms. Everything above is for AltAmino; Anarchy lives in [Anarchy bots](anarchy.md).

## 🤝 Good habits

> [!WARNING]
> **Never write the email, the password or the SID in the code.** Read them from environment
> variables or from a `.env` file you don't push to the repository.

- **Always use the same Device ID.** AltAmino distrusts accounts that keep changing devices.
- **Don't flood AltAmino.** zarpa already respects the server's rate limit; if `RateLimited`
  still comes, wait two minutes without retrying ([Errors](errores.md#rate-limit)).
- **Follow each community's rules:** a bot is one more member.

---

<p align="center">
  <a href="primer-bot.md"><b>Start here: your first bot in 5 minutes →</b></a>
</p>
