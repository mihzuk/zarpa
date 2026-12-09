<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › Errores</sub>

# Errores

Todas las excepciones están en `zarpa.exceptions`. Hay dos familias:

- **`AminoError`**: AltAmino contestó con un error (sin permiso, no existe, demasiadas peticiones...).
  Se elige por el código que manda el servidor (`api:statuscode`).
- **`LibraryError`**: el error es de cómo se usó zarpa (un tipo de archivo sin indicar, un
  argumento de otro tipo...).
- **`ConnectionFailed`**: no se pudo llegar a AltAmino (sin internet, el DNS no encuentra el
  servidor, la conexión segura falló o tardó demasiado). Ver [Sin conexión](#sin-conexión).
- **`InvalidResponse`**: AltAmino contestó con una página HTML (502, 503...) en vez de JSON: su
  servidor está fallando. Ver [Servidor caído y sesión caducada](#servidor-caído-y-sesión-caducada).

```python
from zarpa import exceptions

try:
    await sub.delete_message(chat_id, message_id, asStaff=True, reason="Spam")
except exceptions.AccessDenied:
    print("La cuenta no es staff de esa comunidad")
except exceptions.UnexistentData:
    print("Ese mensaje ya no existe")
except exceptions.AminoError as error:
    print("AltAmino dijo que no:", error.code, error)
```

Cada error guarda el código de AltAmino en `error.code` (por ejemplo, `107`) y la respuesta completa
en `error.response`.

## Las más habituales

| Excepción | Qué significa |
|---|---|
| `InvalidAccountOrPassword`, `InvalidEmail`, `InvalidPassword` | Datos de inicio de sesión incorrectos. |
| `InvalidSession` | La sesión caducó: vuelve a iniciar sesión. |
| `VerificationRequired`, `InvalidDevice` | AltAmino quiere verificar el dispositivo (usa siempre el mismo Device ID). |
| `RateLimited` | Te pasaste del límite de peticiones (código 270): mira [Límite de peticiones](#límite-de-peticiones). |
| `TooManyRequests` | Demasiadas peticiones seguidas: espera y ve más despacio. |
| `AccessDenied` | Falta permiso (por ejemplo, no ser curador). |
| `ActionNotAllowed` | AltAmino no deja hacer eso a esta cuenta. |
| `UnexistentData`, `RequestedNoLongerExists` | Lo que pides ya no existe. |
| `UserNotMemberOfCommunity` | La cuenta no está en esa comunidad. |
| `YouAreBanned`, `UserBannedByTeamAmino` | La cuenta está baneada. |
| `ServiceUnderMaintenance`, `ServiceUnavailable`, `BadGateway` | AltAmino está caído o en mantenimiento. |
| `SpecifyType`, `UnsupportedArgumentType` | Falta un dato (por ejemplo, el tipo de una imagen en bytes) o sobra uno de otro tipo. |
| `CantProcessData` | AltAmino no entendió la petición (falta un dato o tiene otro tipo); `error.code` es 422. |
| `AlreadyExists`, `AlreadyTaken` | Eso ya existe, o el nombre o el correo ya los usa otra cuenta. |
| `NotEnoughCoinsForAction` | No hay monedas suficientes para lo que pides. |
| `UserStruck` | La cuenta tiene una sanción en la comunidad y no puede hacer eso. |
| `SuspiciousActivity`, `Forbidden` | AltAmino bloqueó la petición por seguridad. |
| `ExpiredRequest` | La petición llegó tarde (revisa la hora del equipo). |
| `InvalidVerificationCode`, `ExpiredVerificationCode`, `VerificationCodeAlreadySent` | Códigos de verificación por correo. |
| `UnknownError` | Un código que zarpa aún no conoce: el texto lleva el código y el mensaje. |

Algunos códigos significan otra cosa en AltAmino que en el Amino original. Sus errores nuevos
heredan de los antiguos, así que un `except` viejo los sigue capturando: `UserStruck` es también
`UserNotMemberOfCommunity`, `RateLimited` es `VerificationRequired`, `NotEnoughCoinsForAction` es
`NotEnoughCoins`, `AlreadyTaken` es `UnsupportedEmail` e `InternalServerError` es
`RequestedNoLongerExists`.

## Límite de peticiones

AltAmino limita las peticiones de cada cuenta por grupos: publicar un blog (1 por segundo), mandar
mensajes (3 por segundo), crear chats (1 por minuto), propinas (5 por minuto), reacciones (20 por
minuto)... Si te pasas, no avisa con «demasiadas peticiones»: lanza `RateLimited` con un enlace a un
captcha y castiga a la cuenta dos minutos.

> [!CAUTION]
> **Los dos minutos vuelven a empezar con cada petición nueva.** Reintentar enseguida lo empeora:
> si te llega `RateLimited`, para y espera dos minutos.

Para que no pase, zarpa ya espera solo antes de mandar la petición que se pasaría del límite (con
`asyncio.sleep` en el cliente asíncrono, sin bloquear al resto del bot). Las peticiones de lectura y
los grupos sin límite salen sin esperar. Si tienes tu propio control, puedes apagarlo:

```python
client.req.limiter.enabled = False
```

## En los eventos

Un error dentro de un manejador no para el bot: zarpa lo registra y sigue. Para tratarlo tú,
usa `@client.error_handler()` ([Eventos y comandos](eventos.md#errores)).

## Servidor caído y sesión caducada

Cuando el servidor de AltAmino falla o se reinicia, contesta con una página HTML (502, 503, 504) en
vez de JSON. zarpa repite un `GET` hasta dos veces (tras 1 y 2 segundos) y, si sigue igual, lanza
`InvalidResponse` con el estado HTTP en `error.status`. Un `POST` o un `DELETE` no se repiten, porque
podrían hacerse dos veces. Es temporal: vuelve a intentarlo más tarde.

La sesión de `login` dura un día. Si AltAmino dice que caducó (`InvalidSession`), zarpa vuelve a
entrar con el mismo correo y contraseña, reconecta el websocket y repite la petición, una sola vez
aunque caduquen muchas peticiones a la vez. Si no puede entrar, ves el `InvalidSession` original.
Con `login_sid` no hay contraseña que usar, así que ahí no se renueva. Para desactivarlo:

```python
client = zarpa.AsyncClient(deviceId=device_id, renew_session=False)
```

## Sin conexión

Si zarpa no llega al servidor de AltAmino lanza `ConnectionFailed` (también es un `ConnectionError`)
con un mensaje que dice qué falló y qué hacer. `error.host` es el servidor y `error.reason` el motivo:

| `reason` | Qué pasó | Qué hacer |
|---|---|---|
| `"dns"` | El DNS de tu red no encuentra el servidor. | Cambia el DNS a 1.1.1.1 u 8.8.8.8 (en Android: DNS privado `one.one.one.one`). Algunas redes bloquean los dominios `.top`. |
| `"tls"` | Falló la conexión segura. | Revisa la fecha y hora del equipo, el proxy o la VPN. |
| `"proxy"` | El proxy no deja pasar. | Revisa su dirección, usuario y contraseña. |
| `"timeout"` | Tardó demasiado. | Conexión lenta o AltAmino ocupado: vuelve a intentarlo. |
| `"connection"` | No hay conexión. | Revisa internet o el firewall. |

```python
try:
    await client.login(email, password)
except exceptions.ConnectionFailed as error:
    print(f"No llego a {error.host} ({error.reason}): {error}")
```

Para saber en qué paso falla, ejecuta en la terminal:

```console
python -m zarpa diagnostico
```

Comprueba el DNS (y, si falla, prueba con 1.1.1.1 y 8.8.8.8), la conexión segura, la API y el
websocket, sin iniciar sesión ni mandar datos de ninguna cuenta. Termina con 0 si todo va bien.

---

<div align="center">

[← Funciones](funciones.md) · [Índice](README.md) · [Proxys →](proxys.md)

</div>
