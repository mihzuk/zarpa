# Changelog

## [0.19.0](https://github.com/mihzuk/zarpa/compare/v0.18.0...v0.19.0) (2026-12-23)


### Novedades

* agradecer propinas, detalle de live-layer, dados y extensiones de chat ([384dfcd](https://github.com/mihzuk/zarpa/commit/384dfcd124de6703fe5117e47352c16708fdf9f0))
* agradecer propinas, detalle de live-layer, dados y extensiones de chat ([d786128](https://github.com/mihzuk/zarpa/commit/d78612808fce216203fff8b0796c5d6319f1e60e))

## [0.18.0](https://github.com/mihzuk/zarpa/compare/v0.17.0...v0.18.0) (2026-12-23)


### Novedades

* zarpa.anarchy, bots de Anarchy (cliente, eventos, webhook y documentación) ([517cd70](https://github.com/mihzuk/zarpa/commit/517cd7006dd3d400ea4e665fe821fb114309ea64))
* zarpa.anarchy, bots de Anarchy (cliente, eventos, webhook y documentación) ([cb7f1e5](https://github.com/mihzuk/zarpa/commit/cb7f1e5ef995a7806de803571261f8389e12c73e))


### Arreglos

* sustituye orjson por json de la biblioteca estándar ([3c82471](https://github.com/mihzuk/zarpa/commit/3c8247189d4f2fd8832463c82e8e65dd0b1c9da5))
* sustituye orjson por json de la biblioteca estándar ([3423d73](https://github.com/mihzuk/zarpa/commit/3423d735458c444c2cc58b7591e5b714b83ffbe4))

## [0.17.0](https://github.com/mihzuk/zarpa/compare/v0.16.0...v0.17.0) (2026-12-09)


### Novedades

* invitaciones a chats y enlaces de invitación a comunidades ([dd54dc4](https://github.com/mihzuk/zarpa/commit/dd54dc4f30a21cf238c73d383fd81e9cd6afaa04))
* invitaciones a chats y enlaces de invitación a comunidades ([35e03d3](https://github.com/mihzuk/zarpa/commit/35e03d3302af3d43b958fe58a3e05f62b2f2924d))
* rutas nuevas del servidor: matrimonio, música del perfil, descubrir, avisos push, fuentes externas y más ([13c68d0](https://github.com/mihzuk/zarpa/commit/13c68d081e6e1d4a346295858ae2d8e7e7a2dd3b))
* rutas nuevas del servidor: matrimonio, música del perfil, descubrir, avisos push, fuentes externas y más ([df41dbf](https://github.com/mihzuk/zarpa/commit/df41dbf2c27bd7427ea314ed91f2cbb33d4e5d48))

## [0.16.0](https://github.com/mihzuk/zarpa/compare/v0.15.1...v0.16.0) (2026-12-09)


### Novedades

* renovar la sesión caducada y repetir los GET con el servidor caído ([1a91869](https://github.com/mihzuk/zarpa/commit/1a918693b3db7808a28c3a33fd15f5e2e1781c4e))
* renovar la sesión caducada y repetir los GET con el servidor caído ([2d554d8](https://github.com/mihzuk/zarpa/commit/2d554d884dea69b95b7fa9491d74baa9bf5d2978))
* reutilizar la conexión HTTP y cerrar el cliente con close() ([6b5ff4b](https://github.com/mihzuk/zarpa/commit/6b5ff4b484194dd7b1760973a1b8407bc2d4febc))
* reutilizar la conexión HTTP y cerrar el cliente con close() ([48adbb0](https://github.com/mihzuk/zarpa/commit/48adbb0c2cef045e93746de7e588dae6089e53f4))


### Arreglos

* ocultar el índice bajo su encabezado ([0a3f8a1](https://github.com/mihzuk/zarpa/commit/0a3f8a1184585fd17fb5e080fec37d48e7038100))
* ocultar el índice bajo su encabezado ([966486b](https://github.com/mihzuk/zarpa/commit/966486be7d1cc904cf8ea5b6a21ea2e98401d7f7))
* versiona recursos de la web de zarpa ([aa8c992](https://github.com/mihzuk/zarpa/commit/aa8c99297012c0cc33368409bffcd29c560e7474))

## [0.15.1](https://github.com/mihzuk/zarpa/compare/v0.15.0...v0.15.1) (2026-12-04)


### Arreglos

* comment_on_wall devuelve el comentario (Comment), como comment_on_global_wall ([932a2f0](https://github.com/mihzuk/zarpa/commit/932a2f09df3a69474505335be2fa3999194ed4d4))

## [0.15.0](https://github.com/mihzuk/zarpa/compare/v0.14.1...v0.15.0) (2026-12-04)


### Novedades

* roles cosméticos de la app de AltAmino, listos para cuando AltAmino los active (cobertura de rutas al 100 %) ([024d6ec](https://github.com/mihzuk/zarpa/commit/024d6ecf2d7fabe9db9399901fdb49b902d59975))

## [0.14.1](https://github.com/mihzuk/zarpa/compare/v0.14.0...v0.14.1) (2026-12-04)


### Arreglos

* los errores de los proxys SOCKS dicen qué falló y disable_file_logging suelta el archivo; pruebas al 100 % ([f123288](https://github.com/mihzuk/zarpa/commit/f123288680ec4f188b7c8d3a54026331660661aa))

## [0.14.0](https://github.com/mihzuk/zarpa/compare/v0.13.0...v0.14.0) (2026-12-04)


### ⚠ BREAKING CHANGES

* se quitan Generator.decode_sid y los sid_to_* (en AltAmino el sid no lleva nada dentro y solo lanzaban DeprecatedFunction), y cambian los nombres de los parámetros client_type, telegram_id y amino_id.

### Novedades

* API camino de la 1.0: objetos en vez de diccionarios, nombres en camelCase y política de estabilidad ([24eee44](https://github.com/mihzuk/zarpa/commit/24eee44dc2fedbc59d77615e97ec532afe2081e4))
* edit_profile cambia también el fondo del perfil (color e imagen) y la galería ([cb1d268](https://github.com/mihzuk/zarpa/commit/cb1d268cb3e41b588ee27f24bd39fb1a504682ae))
* el registro ya no muestra la contraseña ni el SID, los fallos de red dicen qué pasó y python -m zarpa diagnostico ([8b8c629](https://github.com/mihzuk/zarpa/commit/8b8c62981f3cfd1865060c42e66ce7d103ad6144))
* lo propio de la app de AltAmino: cosméticos, insignias, personajes de chat, modo RPG, nota y música del perfil, ver una vez y check-in de todas las comunidades ([87caf60](https://github.com/mihzuk/zarpa/commit/87caf600b1c5060c2f824138c75a967276a1ed36))

## [0.13.0](https://github.com/mihzuk/zarpa/compare/v0.12.0...v0.13.0) (2026-12-04)


### Novedades

* subir el paquete del tema de la comunidad (upload_theme_pack), lo único del servidor que zarpa no podía hacer ([ec682b0](https://github.com/mihzuk/zarpa/commit/ec682b03fe94110080f355c775bd7aa1ff7088e5))

## [0.12.0](https://github.com/mihzuk/zarpa/compare/v0.11.0...v0.12.0) (2026-12-04)


### Novedades

* objetos con tipo para la tienda, stickers, burbujas, marcos, propinas, visitas, categorías, reacciones, marcadores, carpeta compartida, clubs de fans, reportes y avisos ([a30999c](https://github.com/mihzuk/zarpa/commit/a30999cb420eeb51cdc8f3027009c2b2db05fc62))
* tipos estrictos en toda la librería (mypy --strict en la CI) ([a23e018](https://github.com/mihzuk/zarpa/commit/a23e018a641176d4c3d836efa7a34ff69addbbe3))


### Arreglos

* get_community_client acepta el ID de la comunidad como número ([345a451](https://github.com/mihzuk/zarpa/commit/345a451875ac8c3a9b975afc340c49b3feb33d36))
* login_sid funciona en AltAmino (pide el sid y el ID de la cuenta) y los sid_to_* avisan de que no se pueden descifrar ([0ddeac3](https://github.com/mihzuk/zarpa/commit/0ddeac328aecbbc1e08e0d91de061c2c3b8d6828))
* MediaObject.mediaValue es el enlace (str), no un diccionario ([a9229bd](https://github.com/mihzuk/zarpa/commit/a9229bdbd8f83bd6b31d722ba97e7544883bc546))
* sala de proyección con los valores de la app (pausa 3, salir con t=103, duración y miniatura) y documentado que el vídeo va por Agora ([7a9407f](https://github.com/mihzuk/zarpa/commit/7a9407f87a0a11359f89ab0a43770b1d382cefe4))

## [0.11.0](https://github.com/mihzuk/zarpa/compare/v0.10.0...v0.11.0) (2026-12-04)


### Novedades

* carpeta compartida completa, stickers propios, clubs de fans, compras en la tienda, Amino+ y ordenar las comunidades de la cuenta ([a0ac085](https://github.com/mihzuk/zarpa/commit/a0ac085f8f69b85cf530c9e6c812422742d3deda))
* cliente global con todas las funciones de comunidad y las rutas que faltaban del servidor (cobertura del 100 %) ([abadf86](https://github.com/mihzuk/zarpa/commit/abadf863422b82d94c434abc4a1a7b43e0de408e))
* guía «tu primer bot en 5 minutos», ejemplos de moderación, juego, encuestas y música, prueba de reconexión y comprobación en vivo ([905fb5d](https://github.com/mihzuk/zarpa/commit/905fb5d589f6ff5adafe93b0ee33b9228be76207))
* límite de peticiones como el de AltAmino, errores con su código y los propios de AltAmino, y cobertura automática de las rutas del servidor ([cc0574a](https://github.com/mihzuk/zarpa/commit/cc0574a524ca0babe8f2f4d3c46861aebd96f78e))
* los objetos de respuesta se leen también como diccionario, y wikis, blogs globales, comentarios globales y el historial de monedas salen con su objeto ([bf95076](https://github.com/mihzuk/zarpa/commit/bf950768b6ee034ea1da21c978ef8d9671783afd))
* pedir la palabra y gestionar la cola en las salas, quitar la presentación, chats abiertos, quién está en la sala y marcar como leído por el websocket; las respuestas de las salas llegan con nombre ([ccde18e](https://github.com/mihzuk/zarpa/commit/ccde18e8eed3da8b35ee04ccc72493a72e9bb4a7))


### Arreglos

* el cliente síncrono llama a los manejadores de errores, ignora los mensajes sin datos e is_command no falla con manejadores que guardan listas ([74a7959](https://github.com/mihzuk/zarpa/commit/74a7959dd6aaeb057f8ef30a19a9eb24c49cdcc1))

## [0.10.0](https://github.com/mihzuk/zarpa/compare/v0.9.0...v0.10.0) (2026-12-04)


### Novedades

* quizzes, wikis, catálogo, marcadores, categorías, comentarios editables y blogs globales ([271c30b](https://github.com/mihzuk/zarpa/commit/271c30b1532cc15061bcf4243589c0c3cb887405))
* reacciones, editar mensajes, silenciar, fijar, propinas y búsquedas en los chats ([a51d88d](https://github.com/mihzuk/zarpa/commit/a51d88d63d017838c4e209f28a88dbd5b9e6b085))

## [0.9.0](https://github.com/mihzuk/zarpa/compare/v0.8.0...v0.9.0) (2026-12-03)


### Novedades

* el resto de lecturas del sondeo bruto (bloqueos, perfil global, capas en directo, tienda, plantillas de burbujas...) ([94a466e](https://github.com/mihzuk/zarpa/commit/94a466ee8cd1c1a0ead0e5c1a66da6f77c6667cd))
* escrituras de la auditoría (comentarios, likes, encuestas, propinas, perfil, enlaces) y respuestas a comentarios ([388bf43](https://github.com/mihzuk/zarpa/commit/388bf4372c52b9c659491ddc6b65db4f08c9369e))
* lecturas de la auditoría (comentarios de blogs, wikis, historias, chats públicos, visitas, estadísticas, monedas...) ([3dfbc7d](https://github.com/mihzuk/zarpa/commit/3dfbc7d1841de5a7e7e5189a4061b833a4e8c7b6))
* lecturas encontradas con el sondeo bruto de rutas (búsquedas, staff, normas, tendencias, recordatorios, tienda...) ([2b0ba25](https://github.com/mihzuk/zarpa/commit/2b0ba25e1d1ff4d2fb74e7b88e78e7c273867036))


### Arreglos

* edit_chat ya no borra el anuncio del chat y permite ponerlo, fijarlo o quitarlo ([8083a2d](https://github.com/mihzuk/zarpa/commit/8083a2d92a9b97e962f284d065b2b0bd0633cd12))

## [0.8.0](https://github.com/mihzuk/zarpa/compare/v0.7.0...v0.8.0) (2026-12-03)


### Novedades

* solicitudes para unirse y enlaces de invitación a la comunidad (para líderes) ([1a49e11](https://github.com/mihzuk/zarpa/commit/1a49e118483f048e6c95f1e17c3f0af692e69102))

## [0.7.0](https://github.com/mihzuk/zarpa/compare/v0.6.0...v0.7.0) (2026-12-03)


### Novedades

* ponerse un marco con apply_avatar_frame ([ae61f6f](https://github.com/mihzuk/zarpa/commit/ae61f6f33cacd07df1154936c5226bc2d45beaf2))

## [0.6.0](https://github.com/mihzuk/zarpa/compare/v0.5.0...v0.6.0) (2026-12-03)


### Novedades

* invitar a chats, editarlos, cambiar el fondo, usar burbujas y marcar notificaciones como leídas ([5445c2a](https://github.com/mihzuk/zarpa/commit/5445c2ac0de14965d896d975f052a7bbefaf7c7a))

## [0.5.0](https://github.com/mihzuk/zarpa/compare/v0.4.0...v0.5.0) (2026-12-03)


### Novedades

* en línea, seguidores, notificaciones, reportes, marcos, burbujas y stickers ([03457d2](https://github.com/mihzuk/zarpa/commit/03457d2734e01d28a128ef4894a8182886ad18ee)), closes [#9](https://github.com/mihzuk/zarpa/issues/9)

## [0.4.0](https://github.com/mihzuk/zarpa/compare/v0.3.0...v0.4.0) (2026-12-03)


### Novedades

* el cliente síncrono tiene todo lo del asíncrono ([71d7176](https://github.com/mihzuk/zarpa/commit/71d7176489738ed481fad39bdf0f4654ccb45eb6)), closes [#11](https://github.com/mihzuk/zarpa/issues/11)
* paginate para recorrer listas largas, por posición o por token ([6a97c12](https://github.com/mihzuk/zarpa/commit/6a97c12a82b10c7e26ad0959180d79142947fa12)), closes [#10](https://github.com/mihzuk/zarpa/issues/10)

## [0.3.0](https://github.com/mihzuk/zarpa/compare/v0.2.0...v0.3.0) (2026-12-03)


### Novedades

* tipos completos: py.typed y mypy en el CI ([fb0b10f](https://github.com/mihzuk/zarpa/commit/fb0b10faf9e0d780e8876fb4c6e3347210969f53)), closes [#12](https://github.com/mihzuk/zarpa/issues/12)


### Arreglos

* los eventos de escribiendo y grabando llegan a sus manejadores ([ca6e31b](https://github.com/mihzuk/zarpa/commit/ca6e31b2a7a0a5e2bd9d6b1158c1fe717860adfe))
* upload_media acepta bytes en todos los clientes y el cliente síncrono entra y sale de chats ([92994e1](https://github.com/mihzuk/zarpa/commit/92994e1ed22d0297400742ec83de8acc8c3e6a4d))

## [0.2.0](https://github.com/mihzuk/zarpa/compare/v0.1.1...v0.2.0) (2026-12-03)


### Novedades

* lo que Bigotes hacía a mano: blogs con imágenes, blogs de un usuario, subir bytes, notas de voz y dejar de escribir ([3e465b2](https://github.com/mihzuk/zarpa/commit/3e465b29a4e5023e1c731f4953408a6b42741238))

## [0.1.1](https://github.com/mihzuk/zarpa/compare/v0.1.0...v0.1.1) (2026-12-03)


### Arreglos

* el mensaje enviado trae su messageId ([210a60d](https://github.com/mihzuk/zarpa/commit/210a60d76b081b5e445600a8f1748cf56686db1d))

## 0.1.0 (2026-12-03)


### ⚠ BREAKING CHANGES

* la librería pasa a llamarse zarpa: se instala como `zarpa` y se importa como `zarpa` en vez de `altamino` (`from zarpa import AsyncClient`).

### Novedades

* zarpa, librería propia a partir del fork de altamino.py, con su historial, sus arreglos y las funciones nuevas probadas en vivo ([5d14d34](https://github.com/mihzuk/zarpa/commit/5d14d34d3c6893e3377de4dc530a89498ea6860c), [413ab50](https://github.com/mihzuk/zarpa/commit/413ab50788eebda13936287121f337065d1cbcce))
* importarla ya no hace peticiones a internet
