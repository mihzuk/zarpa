<p align="center">
  <a href="../README.md"><img src="imagenes/zarpa.svg" width="96" alt="zarpa"></a>
</p>

<h1 align="center">Documentación de zarpa</h1>

<p align="center">
  <sub>Todo lo que necesitas para que tu bot de AltAmino hable, escuche y modere.</sub>
</p>

<p align="center">
  <sub>🌐 Español · <a href="en/README.md">English</a></sub>
</p>

zarpa es una **librería de Python para crear bots de AltAmino**. Se instala con `pip install zarpa`
y se encarga de hablar con la API de AltAmino (iniciar sesión, firmar las peticiones, el
websocket) para que tu bot solo tenga que decir qué hacer.

## 🧭 Por dónde empezar

| | Página | Qué vas a aprender |
|:-:|---|---|
| 🚀 | [Tu primer bot en 5 minutos](primer-bot.md) | De cero a un bot que contesta. |
| 1 | [Empezar](empezar.md) | Instalarla, el Device ID, iniciar sesión y tu primer bot. |
| ❓ | [¿Cómo hago...?](preguntas.md) | Las preguntas de siempre (conectar, mandar mensajes, donar, moderar...) con su código. |
| 2 | [Clientes](clientes.md) | El cliente global y el de cada comunidad, asíncrono o síncrono. |
| 3 | [Eventos y comandos](eventos.md) | Escuchar el chat en tiempo real, comandos, middlewares y errores. |
| 4 | [Funciones](funciones.md) | Todo lo que se puede pedir a AltAmino, por temas. |
| 5 | [Errores](errores.md) | Qué excepciones lanza y cómo capturarlas. |
| 6 | [Proxys](proxys.md) | HTTP y SOCKS, uno o varios. |
| 7 | [Registro](registro.md) | Ver qué hace zarpa por dentro (logging). |
| 8 | [Estabilidad y versiones](estabilidad.md) | Qué puede cambiar entre versiones y cómo se avisa. |

## 🧪 Ejemplos

En la carpeta [`ejemplos/`](../ejemplos) hay bots completos, listos para copiar:

| Ejemplo | Qué hace |
|---|---|
| [`eco.py`](../ejemplos/eco.py) | Repite lo que le escriben. |
| [`comandos.py`](../ejemplos/comandos.py) | Comandos con prefijo, un middleware y un manejador de errores. |
| [`bienvenidas.py`](../ejemplos/bienvenidas.py) | Saluda a quien entra a un chat. |
| [`blog_con_imagen.py`](../ejemplos/blog_con_imagen.py) | Sube una imagen y publica un blog con ella. |
| [`moderacion.py`](../ejemplos/moderacion.py) | Borra palabras prohibidas y enlaces, avisa y echa a la tercera. |
| [`adivina.py`](../ejemplos/adivina.py) | Un juego de adivinar un número, con una partida por chat. |
| [`encuesta.py`](../ejemplos/encuesta.py) | `!encuesta Pregunta \| a \| b` publica una encuesta. |
| [`musica.py`](../ejemplos/musica.py) | Música de YouTube en la sala de proyección de un chat. |

## 🟣 También para Anarchy

[Anarchy](https://anarchyapps.org) es otra app de comunidades con una API oficial para bots. zarpa
la trae aparte, en `zarpa.anarchy`: mensajes con botones, fotos, embeds, el perfil del bot y las
salas en vivo. Todo lo de arriba es de AltAmino; lo de Anarchy está en
[Bots de Anarchy](anarchy.md).

## 🤝 Buenas costumbres

> [!WARNING]
> **Nunca escribas el correo, la contraseña ni el SID en el código.** Léelos de variables de
> entorno o de un archivo `.env` que no subas al repositorio.

- **Usa siempre el mismo Device ID.** AltAmino recela de las cuentas que cambian de dispositivo.
- **No satures a AltAmino.** zarpa ya respeta el límite de peticiones del servidor; si aun así
  llega `RateLimited`, espera dos minutos sin reintentar ([Errores](errores.md#límite-de-peticiones)).
- **Respeta las normas de cada comunidad:** un bot es un miembro más.

---

<p align="center">
  <a href="primer-bot.md"><b>Empieza aquí: tu primer bot en 5 minutos →</b></a>
</p>
