# Errores

Todas las excepciones están en `zarpa.exceptions`. Hay dos familias:

- **`AminoError`**: AltAmino contestó con un error (sin permiso, no existe, demasiadas peticiones...).
  Se elige por el código que manda el servidor (`api:statuscode`).
- **`LibraryError`**: el error es de cómo se usó zarpa (un tipo de archivo sin indicar, un
  argumento de otro tipo...).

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
captcha y **castiga a la cuenta dos minutos, que vuelven a empezar con cada petición nueva**. Por
eso, reintentar enseguida lo empeora: si te llega, para y espera dos minutos.

Para que no pase, zarpa ya espera solo antes de mandar la petición que se pasaría del límite (con
`asyncio.sleep` en el cliente asíncrono, sin bloquear al resto del bot). Las peticiones de lectura y
los grupos sin límite salen sin esperar. Si tienes tu propio control, puedes apagarlo:

```python
client.req.limiter.enabled = False
```

## En los eventos

Un error dentro de un manejador no para el bot: zarpa lo registra y sigue. Para tratarlo tú,
usa `@client.error_handler()` ([Eventos y comandos](eventos.md#errores)).
