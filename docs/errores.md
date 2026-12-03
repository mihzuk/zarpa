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
    print("AltAmino dijo que no:", error)
```

## Las más habituales

| Excepción | Qué significa |
|---|---|
| `InvalidAccountOrPassword`, `InvalidEmail`, `InvalidPassword` | Datos de inicio de sesión incorrectos. |
| `InvalidSession` | La sesión caducó: vuelve a iniciar sesión. |
| `VerificationRequired`, `InvalidDevice` | AltAmino quiere verificar el dispositivo (usa siempre el mismo Device ID). |
| `TooManyRequests` | Demasiadas peticiones seguidas: espera y ve más despacio. |
| `AccessDenied` | Falta permiso (por ejemplo, no ser curador). |
| `ActionNotAllowed` | AltAmino no deja hacer eso a esta cuenta. |
| `UnexistentData`, `RequestedNoLongerExists` | Lo que pides ya no existe. |
| `UserNotMemberOfCommunity` | La cuenta no está en esa comunidad. |
| `YouAreBanned`, `UserBannedByTeamAmino` | La cuenta está baneada. |
| `ServiceUnderMaintenance`, `ServiceUnavailable`, `BadGateway` | AltAmino está caído o en mantenimiento. |
| `SpecifyType`, `UnsupportedArgumentType` | Falta un dato (por ejemplo, el tipo de una imagen en bytes) o sobra uno de otro tipo. |
| `UnknownError` | Un código que zarpa aún no conoce: el texto lleva el código y el mensaje. |

Todas las de AltAmino guardan la respuesta completa por si necesitas más detalle.

## En los eventos

Un error dentro de un manejador no para el bot: zarpa lo registra y sigue. Para tratarlo tú,
usa `@client.error_handler()` ([Eventos y comandos](eventos.md#errores)).
