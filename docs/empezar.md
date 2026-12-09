<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › Empezar</sub>

# Empezar

## Instalar

```bash
pip install zarpa
```

Necesita Python 3.11 o más nuevo. En un bot en producción, fija la versión que uses (la última
está en [PyPI](https://pypi.org/project/zarpa/)) para que una actualización no te pille por sorpresa:

<!-- x-release-please-start-version -->
```bash
pip install "zarpa==0.16.0"
```
<!-- x-release-please-end -->

> [!TIP]
> ¿No conecta? Comprueba si el equipo llega a AltAmino (DNS, conexión segura, API y websocket):
>
> ```bash
> python -m zarpa diagnostico
> ```

## El Device ID

AltAmino identifica cada dispositivo con un Device ID. Si creas el cliente sin él, zarpa genera
uno y te lo muestra en el registro.

> [!IMPORTANT]
> **Guárdalo y úsalo siempre.** Si cambia en cada arranque, AltAmino puede pedir verificaciones
> o bloquear la cuenta.

```python
from zarpa import AsyncClient

client = AsyncClient(deviceId="EL_DEVICE_ID_QUE_GUARDASTE")
```

## Iniciar sesión

Con correo y contraseña:

```python
await client.login("correo@ejemplo.com", "contraseña")
```

O con una sesión que ya tengas (no gasta un inicio de sesión nuevo). AltAmino pide el SID junto
con el ID de su cuenta, así que guarda los dos tras el `login` (la sesión dura un día):

```python
sid, uid = client.sid, client.userId          #tras client.login(...)
await otro_cliente.login_sid(sid, uid)        #más tarde
```

Tras iniciar sesión, `client.me` tiene los datos de la cuenta (`client.me.auid` es su ID) y,
si el websocket está activado (lo está por defecto), zarpa se conecta para recibir los mensajes.

### Las credenciales, fuera del código

```python
import os

await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
```

Con un archivo `.env` y la librería `python-dotenv`, llama a `load_dotenv()` antes.

> [!WARNING]
> Añade `.env` a tu `.gitignore`: tiene la contraseña del bot.

## Tu primer bot

```python
import asyncio
import os

from zarpa import AsyncClient
from zarpa.objects.args import wsEvent

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])


@client.event(wsEvent.on_text_message)
async def al_recibir(event):
    if event.message.content == "!hola":
        await event.sub_client.send_message(event.message.chatId, "¡Hola!")


async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    await client.socket_wait()


asyncio.run(main())
```

- `@client.event(...)` registra una función para un tipo de evento ([Eventos](eventos.md)).
- `event.sub_client` es el cliente de la comunidad donde llegó el mensaje ([Clientes](clientes.md)).
- `client.socket_wait()` mantiene el programa vivo mientras el websocket escucha.

Siguiente: [Clientes](clientes.md).

---

<div align="center">

[← Tu primer bot](primer-bot.md) · [Índice](README.md) · [¿Cómo hago...? →](preguntas.md)

</div>
