<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › Estabilidad y versiones</sub>

# Estabilidad y versiones

zarpa sigue el [versionado semántico](https://semver.org/lang/es/): `MAYOR.MENOR.PARCHE`.

- **PARCHE** (1.0.**1**): arreglos. Tu bot sigue funcionando igual.
- **MENOR** (1.**1**.0): cosas nuevas (funciones, parámetros opcionales, campos en los objetos). Lo
  que ya usabas no cambia.
- **MAYOR** (**2**.0.0): lo único que puede romper código que funcionaba.

## Qué cuenta como API pública

Todo lo que no empieza por `_`:

- los clientes (`Client`, `AsyncClient` y los de comunidad), sus funciones, sus parámetros y lo que
  devuelven;
- los objetos de `zarpa.objects.resp` y sus atributos, y las constantes de `zarpa.objects.args`;
- las excepciones de `zarpa.exceptions`;
- los eventos del websocket y sus decoradores.

Los módulos internos (`zarpa.api._async`, `zarpa.utils.requester`...) pueden cambiar en cualquier
versión: úsalos a través de los clientes.

## Qué no rompe nada (puede llegar en una versión menor)

- Funciones, parámetros opcionales y atributos nuevos.
- Que una función que devolvía un diccionario devuelva un objeto de `zarpa.objects.resp`: los
  objetos también se leen como diccionarios (`perfil["nickname"]`, `perfil.get("nickname")`).
- Un aviso (`DeprecationWarning`) en algo que se va a quitar.

## Cómo se quita algo

Nada desaparece de golpe. Antes de quitarlo:

1. Avisa con un `DeprecationWarning` que dice qué usar en su lugar, al menos durante una versión
   menor.
2. Se quita solo en la siguiente versión mayor.

> [!TIP]
> Para ver los avisos mientras desarrollas: `python -W default::DeprecationWarning tu_bot.py`.

## Nombres

- Los atributos de los objetos de respuesta usan el nombre del campo de AltAmino, en camelCase
  (`perfil.aminoId`, `blog.blogId`, `chat.membersCount`). `uid` y `ndcId` se llaman `userId` y `comId`.
- Los parámetros de las funciones también van en camelCase (`chatId`, `replyTo`, `pageToken`).
- Lo que es solo de Python (opciones del cliente como `user_agent`, `Page.next_page_token`) va en
  snake_case.

En la 1.0 los nombres en snake_case de `UserProfile`, `Account` y `AuthData` (`amino_id`,
`created_time`...) pasaron a camelCase. Los de antes siguen funcionando con un aviso y se quitan en
la 2.0.

## Si AltAmino cambia algo

zarpa habla con un servidor que no controla. Si AltAmino cambia una ruta o un campo, zarpa se
adapta en una versión de parche o menor manteniendo lo que ves igual siempre que se pueda. Si
AltAmino quita algo, la función lanza un error claro en vez de devolver datos falsos.

---

<div align="center">

[← Registro](registro.md) · [Índice](README.md)

</div>
