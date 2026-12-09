<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › Errors</sub>

# Errors

Every exception is in `zarpa.exceptions`. There are these families:

- **`AminoError`**: AltAmino answered with an error (no permission, doesn't exist, too many
  requests...). It's picked by the code the server sends (`api:statuscode`).
- **`LibraryError`**: the error comes from how zarpa was used (a file type not given, an argument
  of another type...).
- **`ConnectionFailed`**: AltAmino couldn't be reached (no internet, the DNS can't find the
  server, the secure connection failed or took too long). See [Offline](#offline).
- **`InvalidResponse`**: AltAmino answered with an HTML page (502, 503...) instead of JSON: its
  server is failing. See [Server down and expired session](#server-down-and-expired-session).

```python
from zarpa import exceptions

try:
    await sub.delete_message(chat_id, message_id, asStaff=True, reason="Spam")
except exceptions.AccessDenied:
    print("The account isn't staff in that community")
except exceptions.UnexistentData:
    print("That message doesn't exist anymore")
except exceptions.AminoError as error:
    print("AltAmino said no:", error.code, error)
```

Every error keeps AltAmino's code in `error.code` (for example, `107`) and the whole response in
`error.response`.

## The most common ones

| Exception | What it means |
|---|---|
| `InvalidAccountOrPassword`, `InvalidEmail`, `InvalidPassword` | Wrong login details. |
| `InvalidSession` | The session expired: log in again. |
| `VerificationRequired`, `InvalidDevice` | AltAmino wants to verify the device (always use the same Device ID). |
| `RateLimited` | You went over the request limit (code 270): see [Rate limit](#rate-limit). |
| `TooManyRequests` | Too many requests in a row: wait and slow down. |
| `AccessDenied` | Missing permission (for example, not being a curator). |
| `ActionNotAllowed` | AltAmino doesn't let this account do that. |
| `UnexistentData`, `RequestedNoLongerExists` | What you ask for doesn't exist anymore. |
| `UserNotMemberOfCommunity` | The account isn't in that community. |
| `YouAreBanned`, `UserBannedByTeamAmino` | The account is banned. |
| `ServiceUnderMaintenance`, `ServiceUnavailable`, `BadGateway` | AltAmino is down or under maintenance. |
| `SpecifyType`, `UnsupportedArgumentType` | A value is missing (for example, the type of an image in bytes) or one has the wrong type. |
| `CantProcessData` | AltAmino didn't understand the request (a value is missing or has another type); `error.code` is 422. |
| `AlreadyExists`, `AlreadyTaken` | That already exists, or another account already uses the name or the email. |
| `NotEnoughCoinsForAction` | Not enough coins for what you ask. |
| `UserStruck` | The account has a strike in the community and can't do that. |
| `SuspiciousActivity`, `Forbidden` | AltAmino blocked the request for security. |
| `ExpiredRequest` | The request arrived late (check the machine's clock). |
| `InvalidVerificationCode`, `ExpiredVerificationCode`, `VerificationCodeAlreadySent` | Email verification codes. |
| `UnknownError` | A code zarpa doesn't know yet: the text has the code and the message. |

Some codes mean something else in AltAmino than in the original Amino. Their new errors inherit
from the old ones, so an old `except` still catches them: `UserStruck` is also
`UserNotMemberOfCommunity`, `RateLimited` is `VerificationRequired`, `NotEnoughCoinsForAction` is
`NotEnoughCoins`, `AlreadyTaken` is `UnsupportedEmail` and `InternalServerError` is
`RequestedNoLongerExists`.

## Rate limit

AltAmino limits each account's requests by groups: posting a blog (1 per second), sending
messages (3 per second), creating chats (1 per minute), tips (5 per minute), reactions (20 per
minute)... If you go over, it doesn't say "too many requests": it raises `RateLimited` with a
link to a captcha and punishes the account for two minutes.

> [!CAUTION]
> **The two minutes start again with every new request.** Retrying right away makes it worse:
> if you get `RateLimited`, stop and wait two minutes.

So that it doesn't happen, zarpa already waits by itself before sending the request that would
go over the limit (with `asyncio.sleep` in the async client, without blocking the rest of the
bot). Read requests and groups without a limit go out without waiting. If you have your own
control, you can turn it off:

```python
client.req.limiter.enabled = False
```

## In events

An error inside a handler doesn't stop the bot: zarpa logs it and goes on. To handle it
yourself, use `@client.error_handler()` ([Events and commands](eventos.md#errors)).

## Server down and expired session

When AltAmino's server fails or restarts, it answers with an HTML page (502, 503, 504) instead of
JSON. zarpa repeats a `GET` up to twice (after 1 and 2 seconds) and, if it keeps failing, raises
`InvalidResponse` with the HTTP status in `error.status`. A `POST` or a `DELETE` isn't repeated,
since it could happen twice. It's temporary: try again later.

A `login` session lasts a day. If AltAmino says it expired (`InvalidSession`), zarpa logs in again
with the same email and password, reconnects the websocket and repeats the request, only once even
if many requests expire at the same time. If it can't log in, you get the original `InvalidSession`.
`login_sid` has no password to use, so it isn't renewed there. To turn it off:

```python
client = zarpa.AsyncClient(deviceId=device_id, renew_session=False)
```

## Offline

If zarpa can't reach AltAmino's server it raises `ConnectionFailed` (it's also a
`ConnectionError`) with a message that says what failed and what to do. `error.host` is the
server and `error.reason` the cause:

| `reason` | What happened | What to do |
|---|---|---|
| `"dns"` | Your network's DNS can't find the server. | Change the DNS to 1.1.1.1 or 8.8.8.8 (on Android: private DNS `one.one.one.one`). Some networks block `.top` domains. |
| `"tls"` | The secure connection failed. | Check the machine's date and time, the proxy or the VPN. |
| `"proxy"` | The proxy doesn't let it through. | Check its address, user and password. |
| `"timeout"` | It took too long. | Slow connection or AltAmino busy: try again. |
| `"connection"` | There's no connection. | Check the internet or the firewall. |

```python
try:
    await client.login(email, password)
except exceptions.ConnectionFailed as error:
    print(f"Can't reach {error.host} ({error.reason}): {error}")
```

To find out which step fails, run in the terminal:

```console
python -m zarpa diagnostico
```

It checks the DNS (and, if it fails, tries 1.1.1.1 and 8.8.8.8), the secure connection, the API
and the websocket, without logging in or sending any account's data. It exits with 0 if all is
well.

---

<div align="center">

[← Functions](funciones.md) · [Index](README.md) · [Proxies →](proxys.md)

</div>
