<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › Stability and versions</sub>

# Stability and versions

zarpa follows [semantic versioning](https://semver.org/): `MAJOR.MINOR.PATCH`.

- **PATCH** (1.0.**1**): fixes. Your bot keeps working the same.
- **MINOR** (1.**1**.0): new things (functions, optional parameters, fields in the objects). What
  you already used doesn't change.
- **MAJOR** (**2**.0.0): the only thing that can break code that worked.

## What counts as public API

Everything that doesn't start with `_`:

- the clients (`Client`, `AsyncClient` and the community ones), their functions, their
  parameters and what they return;
- the objects in `zarpa.objects.resp` and their attributes, and the constants in
  `zarpa.objects.args`;
- the exceptions in `zarpa.exceptions`;
- the websocket events and their decorators.

The internal modules (`zarpa.api._async`, `zarpa.utils.requester`...) can change in any version:
use them through the clients.

## What breaks nothing (it can come in a minor version)

- New functions, optional parameters and attributes.
- A function that returned a dictionary returning an object from `zarpa.objects.resp`: objects
  can also be read as dictionaries (`profile["nickname"]`, `profile.get("nickname")`).
- A warning (`DeprecationWarning`) on something that is going away.

## How something is removed

Nothing disappears all at once. Before removing it:

1. It warns with a `DeprecationWarning` that says what to use instead, for at least one minor
   version.
2. It's removed only in the next major version.

> [!TIP]
> To see the warnings while you develop: `python -W default::DeprecationWarning your_bot.py`.

## Names

- The attributes of the response objects use AltAmino's field name, in camelCase
  (`profile.aminoId`, `blog.blogId`, `chat.membersCount`). `uid` and `ndcId` are called `userId`
  and `comId`.
- Function parameters are in camelCase too (`chatId`, `replyTo`, `pageToken`).
- What is Python-only (client options like `user_agent`, `Page.next_page_token`) is in
  snake_case.

In 1.0 the snake_case names of `UserProfile`, `Account` and `AuthData` (`amino_id`,
`created_time`...) moved to camelCase. The old ones keep working with a warning and are removed
in 2.0.

## If AltAmino changes something

zarpa talks to a server it doesn't control. If AltAmino changes a route or a field, zarpa adapts
in a patch or minor version, keeping what you see the same whenever possible. If AltAmino
removes something, the function raises a clear error instead of returning fake data.

---

<div align="center">

[← Logging](registro.md) · [Index](README.md)

</div>
