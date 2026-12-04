# Documentación de zarpa

zarpa es una **librería de Python para crear bots de AltAmino**. Se instala con `pip install zarpa`
y se encarga de hablar con la API de AltAmino (iniciar sesión, firmar las peticiones, el
websocket) para que tu bot solo tenga que decir qué hacer.

## Por dónde empezar

0. [Tu primer bot en 5 minutos](primer-bot.md): de cero a un bot que contesta.
1. [Empezar](empezar.md): instalarla, el Device ID, iniciar sesión y tu primer bot.
2. [Clientes](clientes.md): el cliente global y el de cada comunidad, asíncrono o síncrono.
3. [Eventos y comandos](eventos.md): escuchar el chat en tiempo real, comandos, middlewares y errores.
4. [Funciones](funciones.md): todo lo que se puede pedir a AltAmino, por temas.
5. [Errores](errores.md): qué excepciones lanza y cómo capturarlas.
6. [Proxys](proxys.md): HTTP y SOCKS, uno o varios.
7. [Registro](registro.md): ver qué hace zarpa por dentro (logging).
8. [Estabilidad y versiones](estabilidad.md): qué puede cambiar entre versiones y cómo se avisa.

## Ejemplos

En la carpeta [`ejemplos/`](../ejemplos) hay bots completos, listos para copiar:

- [`eco.py`](../ejemplos/eco.py): repite lo que le escriben.
- [`comandos.py`](../ejemplos/comandos.py): comandos con prefijo, un middleware y un manejador de errores.
- [`bienvenidas.py`](../ejemplos/bienvenidas.py): saluda a quien entra a un chat.
- [`blog_con_imagen.py`](../ejemplos/blog_con_imagen.py): sube una imagen y publica un blog con ella.
- [`moderacion.py`](../ejemplos/moderacion.py): borra palabras prohibidas y enlaces, avisa y echa a la tercera.
- [`adivina.py`](../ejemplos/adivina.py): un juego de adivinar un número, con una partida por chat.
- [`encuesta.py`](../ejemplos/encuesta.py): `!encuesta Pregunta | a | b` publica una encuesta.
- [`musica.py`](../ejemplos/musica.py): música de YouTube en la sala de proyección de un chat.

## Buenas costumbres

- **Nunca escribas el correo, la contraseña ni el SID en el código.** Léelos de variables de
  entorno o de un archivo `.env` que no subas al repositorio.
- **Usa siempre el mismo Device ID.** AltAmino recela de las cuentas que cambian de dispositivo.
- **No satures a AltAmino.** zarpa ya respeta el límite de peticiones del servidor; si aun así
  llega `RateLimited`, espera dos minutos sin reintentar ([Errores](errores.md#límite-de-peticiones)).
- Respeta las normas de cada comunidad: un bot es un miembro más.
