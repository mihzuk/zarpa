<a href="README.md"><img src="imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentación](README.md) › Funciones</sub>

# Funciones

Todo lo que zarpa puede pedir a AltAmino, por temas. Valen igual para el cliente asíncrono (con
`await`) y para el síncrono (sin él). En **Cliente** van las de la cuenta (`client.`); en **Comunidad**, las del cliente de
una comunidad (`sub = client.get_community_client(com_id)` → `sub.`).

Los nombres de los parámetros y lo que devuelve cada una están en su docstring: el editor lo
enseña al escribir la función.

| | Tema | |
|:-:|---|---|
| 👤 | [Cuenta](#cuenta-cliente) | Cliente |
| 🌐 | [Comunidades](#comunidades-cliente) | Cliente |
| 💬 | [Chats globales](#chats-globales-cliente) | Cliente |
| 💬 | [Chats](#chats-comunidad) | Comunidad |
| 📝 | [Blogs](#blogs-comunidad) | Comunidad |
| 🧑‍🤝‍🧑 | [Usuarios](#usuarios-comunidad) | Comunidad |
| 🏘️ | [Comunidad](#comunidad-comunidad) | Comunidad |
| 🎭 | [Lo propio de la app de AltAmino](#lo-propio-de-la-app-de-altamino-comunidad) | Comunidad |
| 🛡️ | [Moderación](#moderación-comunidad-staff) | Comunidad, staff |
| 🏗️ | [Gestión de la comunidad](#gestión-de-la-comunidad-comunidad-acm) | Comunidad, ACM |
| 📜 | [Listas largas](#listas-largas) | |
| ⚡ | [Websocket](#websocket) | |

## Cuenta (Cliente)

| Función | Qué hace |
|---|---|
| `login` | Inicia sesión con correo y contraseña (o `secret`) y conecta el websocket. |
| `login_sid` | Inicia sesión con un SID que ya tengas y el ID de su cuenta. |
| `logout` | Cierra la sesión. |
| `close` | Cierra el websocket y la conexión HTTP; llámala al apagar el bot. |
| `get_account_info` | Los datos de la cuenta. |
| `get_wallet_info` | Las monedas de la cuenta (el monedero es global). |
| `get_coin_history` | Los movimientos de monedas de la cuenta. |
| `get_global_user_info` | El perfil global de alguien (fuera de las comunidades). |
| `get_global_followers` / `get_global_following` / `get_global_visitors` | Seguidores, seguidos y visitas del perfil global. |
| `get_global_wall_comments` / `comment_on_global_wall` / `delete_global_wall_comment` | El muro del perfil global: leer, escribir o responder y borrar. |
| `get_block_list` | A quién ha bloqueado la cuenta y quién la ha bloqueado a ella (global o en la comunidad). |
| `get_global_blocked_users` | A quién ha bloqueado la cuenta, con su perfil global. |
| `get_global_online_users` | Quién está en línea en todo AltAmino. |
| `get_global_notifications_page` | Las notificaciones del perfil global, por páginas. |
| `get_account_basic_info` | Los datos básicos de la propia cuenta (edad, fecha de nacimiento, país). |
| `get_push_settings` / `get_affiliations` | Los avisos al móvil de la cuenta y los IDs de sus comunidades. |
| `change_amino_id` | Cambiar el Amino ID de la cuenta (el nombre de su enlace). |
| `get_membership` | Si la cuenta tiene la suscripción de pago. |
| `follow` / `unfollow` | Seguir o dejar de seguir a alguien (global). |
| `link_telegram` / `unlink_telegram` | Vincular o desvincular una cuenta de Telegram (AltAmino). |
| `reset_password_by_support` | Cambiar la contraseña con un código de soporte. |
| `get_recent_visitors` | Las visitas nuevas del perfil, una fila por comunidad, y el total. |
| `get_birthday` / `set_birthday` | El cumpleaños de la cuenta (privado). |
| `follow_users` | Seguir a varias personas a la vez (hasta 50). |
| `link_community` / `unlink_community` / `reorder_linked_communities` | Las comunidades que se muestran en el perfil global: añadir, quitar y ordenar. |
| `get_card_color_options` | Los colores para la tarjeta del perfil. |
| `get_marriage` / `get_marriage_proposals` / `propose_marriage` / `answer_marriage_proposal` / `divorce` | Matrimonio: ver el de alguien, las propuestas, proponer, aceptar, rechazar o cancelar y divorciarse. |
| `search_music` / `get_youtube_music` / `set_music_clip` / `report_music` | La música del perfil: buscar canciones, usar un vídeo de YouTube, repetir solo un trozo y reportar la de alguien. |
| `get_youtube_video` | Un vídeo de YouTube a través del servidor, para reproducirlo. |
| `get_plus_features` / `get_plus_access` | Qué funciones son de Amino+ y cuáles puede usar la cuenta. |
| `get_wallet_products` | Los paquetes de monedas a la venta. |
| `account_exists` | Si hay una cuenta con ese correo. |

## Comunidades (Cliente)

| Función | Qué hace |
|---|---|
| `get_community_client` | El cliente de una comunidad, por su ID. |
| `get_global_client` | Las funciones del cliente de comunidad en el ámbito global (chats privados, blogs globales...): ver [Clientes](clientes.md#el-cliente-global). |
| `search_communities_by_amino_id` | Buscar comunidades por su Amino ID (el de su enlace); vale también el enlace entero. |
| `get_selected_communities` | Las comunidades que el equipo de AltAmino destaca en la pantalla de descubrir. |
| `get_supported_languages` | Los idiomas que puede tener una comunidad. |
| `get_announcement` | Un anuncio de AltAmino por su ID. |
| `get_joined_communities` | Las comunidades de la cuenta. |
| `get_community_info` | La información de una comunidad. |
| `search_communities` / `get_suggested_communities` / `get_trending_communities` | Buscar comunidades, las sugeridas y las que son tendencia. |
| `get_trending_blogs` | Los blogs que son tendencia en todo AltAmino. |
| `get_announcements` | Los anuncios de AltAmino (novedades de la app). |
| `get_live_layers` | Cuánta gente está haciendo cada cosa ahora (global o en la comunidad). |
| `get_global_blogs` / `get_global_community_info` / `get_global_configuration` | El espacio global de AltAmino (comunidad 0): blogs, información y configuración. |
| `get_global_blog` / `like_global_blog` / `unlike_global_blog` / `get_global_blog_likes` | Un blog del espacio global, darle o quitarle el me gusta y quién se lo dio. |
| `get_global_blog_comments` / `comment_on_global_blog` / `delete_global_blog_comment` | Comentarios en los blogs globales: leer, escribir o responder y borrar. |
| `tip_global_blog` | Dar monedas (donar, dar propina) a un blog global. |
| `get_store_sections` / `get_store_stickers` | Las secciones de la tienda y sus stickers. |
| `get_global_chat_bubbles` / `get_global_avatar_frames` / `get_global_sticker_collections` | Las burbujas, marcos y stickers del perfil global. |
| `get_global_chat_bubble_templates` / `get_chat_bubble_templates` | Las plantillas para hacer burbujas propias (global o en la comunidad). |
| `get_reminders` | Lo pendiente en cada comunidad: chats sin leer, notificaciones, si ya hizo check-in. |
| `get_store_items` | Lo que vende la tienda de AltAmino (marcos y burbujas). |
| `resolve_link` | A qué apunta un enlace de AltAmino (blog, chat, perfil...). |
| `identify_community` | La comunidad de un enlace /c/..., de su Amino ID o de una invitación (/invite/... o su código, con su `invitationId`), y si la cuenta ya está dentro o pidió entrar. |
| `report_global` | Reportar algo del espacio global al equipo de AltAmino. |
| `delete_global_notification` / `clear_global_notifications` | Borrar una notificación global o todas. |
| `add_global_bookmark` / `remove_global_bookmark` / `get_global_bookmarks` | Los marcadores globales de la cuenta. |
| `check_in_all` | El check-in en todas las comunidades de la cuenta de una vez, como el botón de la app de AltAmino. |
| `reorder_communities` | Ordenar las comunidades de la cuenta, como en la lista lateral de la app. |
| `buy_global_store_item` | Comprar algo de la tienda global (gasta monedas). |
| `get_membership_products` / `set_membership_auto_renew` | Lo que cuesta Amino+ y su renovación (solo con Amino+). |
| `get_global_sticker_collection` | Una colección de stickers, con sus stickers. |
| `join_community` / `leave_community` | Entrar o salir de una comunidad. |
| `request_join_community` | Pedir entrar a una comunidad privada. |
| `get_from_link` | Qué hay detrás de un enlace de AltAmino (comunidad, usuario, blog...) y sus IDs. |
| `get_from_id` | El enlace y los datos de un objeto a partir de su ID y tipo. |
| `upload_media` | Subir una imagen o un audio (bytes o archivo); devuelve su enlace en `mediaValue`. |
| `set_proxy` | Cambiar el proxy (ver [Proxys](proxys.md)). |
| `get_popular_communities` / `get_emerging_communities` | Comunidades populares y nuevas que crecen (por idioma o categoría), sin las de la cuenta. |
| `get_managed_communities` | Las comunidades donde la cuenta es líder o agente. |
| `get_highlights` | Lo destacado de AltAmino: lo que elige el equipo y lo popular. |
| `get_spotlight` / `get_discover_chats` / `get_global_stories` | La pantalla de descubrir: lo destacado, los chats de un módulo y las historias globales. |
| `vote_announcement` / `unvote_announcement` | Dar o quitar me gusta a un anuncio de AltAmino. |
| `activate_chat_bubble` / `deactivate_chat_bubble` / `generate_chat_bubble` | Encender o apagar una burbuja de chat propia, o crear una desde una plantilla. |

## Chats globales (Cliente)

Los chats fuera de las comunidades (los de la portada global).

| Función | Qué hace |
|---|---|
| `get_my_chats` | Los chats de la cuenta. |
| `get_recent_chats` | Los chats de la cuenta en todas las comunidades a la vez (también a los que la invitaron). |
| `get_chat_invitations` | Los chats a los que invitaron a la cuenta y aún no ha entrado, de todas las comunidades. |
| `get_chat` / `get_chat_users` | Un chat y sus miembros. |
| `join_chat` / `leave_chat` | Entrar o salir. |
| `send_message` / `send_sticker` / `send_media` | Mandar texto (con `extensions` y `diceLanguage`), sticker o un archivo. |
| `roll_dice` / `flip_coin` | Tirar un dado o lanzar una moneda con el generador del servidor. |
| `thank_chat_tipper` | Agradecer a quien dio monedas a un chat global (anfitrión). |
| `get_reaction_users` / `set_chat_tipping` / `claim_chat_host` / `ring_to_call` / `can_invite_to_chat` / `get_view_once_state` / `get_chat_category` | Lo mismo que en una comunidad (ver Chats), en los chats globales. |

## Chats (Comunidad)

| Función | Qué hace |
|---|---|
| `send_message` | Mandar un texto, con respuesta (`replyId`), menciones (`mentionUserIds`), `extensions` y `diceLanguage`. |
| `send_image` | Una imagen (bytes) con un texto en el mismo mensaje, `spoiler`, `album` y `extensions`. |
| `roll_dice` / `flip_coin` | Tirar un dado o lanzar una moneda con el generador del servidor (`/d{n}`, `/coin`). |
| `send_voice` | Una nota de voz (AAC en bytes). |
| `send_sticker` / `send_media` | Un sticker o un archivo abierto. |
| `get_chat_messages` | Los últimos mensajes de un chat (los borrados salen con otro tipo y sin texto). |
| `get_chat_messages_page` | Una página de mensajes con el token de la siguiente, para recorrer el historial. |
| `delete_message` | Borrar un mensaje: el tuyo, o el de cualquiera con `asStaff=True` y un motivo. |
| `get_message` | Un mensaje de un chat por su ID. |
| `edit_message` | Cambiar el texto de un mensaje tuyo; sale como editado (solo texto, 5 por segundo). |
| `mark_as_read` | Marcar un chat como leído hasta un mensaje. |
| `get_featured_live_chats` | Los chats que el staff destacó en la barra de arriba de la comunidad. |
| `get_reactions` / `add_reaction` / `remove_reaction` | Ver, poner (o cambiar, con `replace=True`) y quitar reacciones con emoji o sticker. La app aún no las muestra, pero existen. |
| `get_my_chats` / `get_chat` / `get_chat_users` | Los chats de la cuenta, uno concreto y sus miembros. |
| `get_chat_invitations` | Los chats de la comunidad a los que invitaron a la cuenta y aún no ha entrado. Se aceptan con `join_chat` y se rechazan con `leave_chat`. |
| `get_public_chats` | Los chats públicos de la comunidad, también en los que no estás. |
| `search_my_chats` / `search_public_chats` | Buscar por título entre tus chats o entre los públicos de la comunidad. |
| `get_active_public_chats` | Los chats públicos donde se está hablando ahora. |
| `mute_chat` / `pin_chat` | Silenciar un chat para la cuenta y fijarlo arriba en la lista (o deshacerlo). |
| `start_chat` | Empezar un chat con alguien (privado por defecto). |
| `join_chat` / `leave_chat` / `delete_chat` | Entrar, salir o borrar un chat. |
| `kick` | Echar a alguien de un chat (como anfitrión). |
| `set_view_only` | Poner o quitar el modo solo lectura. |
| `invite_to_chat` | Invitar a alguien a un chat. |
| `edit_chat` | Cambiar el nombre, la descripción, el icono o el anuncio (fijado o no) de un chat. |
| `set_chat_background` | Cambiar el fondo de un chat. |
| `apply_chat_bubble` | Usar una de tus burbujas en un chat. |
| `add_co_hosts` / `delete_co_host` | Añadir o quitar coanfitriones. |
| `get_co_hosts` | Los coanfitriones de un chat (solo los ve el anfitrión). |
| `set_members_can_invite` | Dejar o no que los miembros inviten a otros. |
| `get_chat_tips` | Las monedas que ha recibido un chat. |
| `tip_chat` / `get_chat_tippers` / `thank_chat_tipper` | Dar monedas (donar, dar propina) a un chat (van al anfitrión, de 1 a 500), ver quién se las ha dado y agradecerle. |
| `get_chat_reputation` | La reputación ganada en las llamadas de un chat. |
| `transfer_host` / `accept_host` | Pasar el chat a otra persona o aceptar que te lo pasen. |
| `get_reaction_users` | Quién reaccionó a un mensaje (o con una reacción concreta). |
| `set_chat_tipping` | Permitir o no las propinas en un chat (anfitrión o coanfitrión). |
| `claim_chat_host` | Quedarse con un chat cuyo anfitrión se fue. |
| `ring_to_call` | Llamar a un miembro del chat a la llamada en curso. |
| `can_invite_to_chat` | Si se puede invitar a alguien a un chat (sin bloqueos y con invitaciones abiertas). |
| `get_view_once_state` | Si un mensaje de una sola vista se abrió o caducó. |
| `get_chat_category` | Los chats públicos de una categoría de explorar. |

## Blogs (Comunidad)

| Función | Qué hace |
|---|---|
| `post_blog` | Publicar un blog, con imágenes arriba (`images=[enlaces]`). |
| `edit_blog` | Cambiar el título y el texto de un blog. |
| `delete_blog` / `delete_wiki` | Borrar un blog o una wiki. |
| `get_blog_info` | Un blog por su ID. |
| `get_recent_blogs` / `get_featured_blogs` | Lo último publicado y lo destacado. |
| `get_more_featured_blogs` | Los blogs de las categorías destacadas. |
| `get_wiki_categories` | Las categorías del catálogo de wikis. |
| `get_blog_comments` / `get_comment_replies` | Los comentarios de un blog y las respuestas a uno. |
| `edit_blog_comment` / `get_comment_likes` | Editar un comentario tuyo de un blog y ver quién le dio me gusta. |
| `search_blogs` | Buscar blogs de la comunidad por texto. |
| `get_hidden_blogs` | Los blogs que el staff ha ocultado (solo staff). |
| `get_category_blogs` | Los blogs de una categoría. |
| `get_blog_likes` / `get_wiki_likes` | Quién dio me gusta a un blog o a una wiki. |
| `get_stories` | Las historias de la comunidad. |
| `get_blog_categories` | Las categorías de blogs de la comunidad. |
| `get_wikis` / `get_user_wikis` / `get_wiki_info` / `get_wiki_comments` | Las wikis del catálogo, las de alguien, una wiki y sus comentarios. |
| `get_recent_blogs_page` | Una página de lo último publicado, con el token de la siguiente. |
| `get_user_blogs` | Las publicaciones de una persona. |
| `like_blog` / `unlike_blog` | Dar o quitar el me gusta. |
| `comment_on_blog` / `delete_blog_comment` | Comentar en un blog (o responder a un comentario) y borrar comentarios. |
| `like_comment` / `unlike_comment` | Dar o quitar el me gusta a un comentario de un blog. |
| `comment_on_wiki` / `delete_wiki_comment` | Comentar en una wiki (o responder, con `replyTo`) y borrar comentarios. |
| `get_wiki_comment_replies` / `edit_wiki_comment` | Las respuestas a un comentario de una wiki (`comment_on_wiki` responde con `replyTo`) y editar uno tuyo. |
| `like_wiki_comment` / `unlike_wiki_comment` / `get_wiki_comment_likes` | Me gusta en los comentarios de una wiki y quién los dio. |
| `create_wiki` / `edit_wiki` | Publicar una wiki (con su tablita de datos `props`) y cambiarle el título o el texto. |
| `get_wiki_contributors` / `set_wiki_contributors` | Quién hizo una wiki y elegir a quién se da crédito. |
| `save_wiki` / `unsave_wiki` / `fork_wiki` | Guardar una wiki del catálogo en tu perfil, quitarla, o hacerte una copia propia. |
| `get_catalog_category` / `get_catalog_wikis` / `get_catalog_previews` | Una categoría del catálogo con sus subcategorías y entradas, sus entradas, y las primeras de varias a la vez. Con el ID de un usuario, sus wikis guardadas. |
| `like_wiki` / `unlike_wiki` | Dar o quitar el me gusta a una wiki. |
| `create_poll` / `vote_poll` | Publicar una encuesta y votar en una. |
| `add_poll_option` / `get_my_poll_votes` | Añadir una respuesta a una encuesta (la cuenta la vota) y en cuáles ha votado la cuenta. |
| `create_quiz` / `answer_quiz` | Publicar un quiz (preguntas, respuestas y la correcta) y responder uno: devuelve la nota. |
| `get_quiz_ranking` / `get_best_quizzes` / `get_trending_quizzes` | El ranking de un quiz, los mejores elegidos por el staff y los más jugados. |
| `tip_blog` / `get_blog_tippers` / `thank_blog_tipper` | Dar monedas (donar, dar propina) a un blog, ver quién le ha dado y agradecerle. |
| `tip_wiki` / `get_wiki_tippers` / `thank_wiki_tipper` | Dar monedas (donar, dar propina) a una wiki, ver quién le ha dado y agradecerle. |
| `get_blog_reactions` / `add_blog_reaction` / `remove_blog_reaction` | Reacciones con emoji o sticker en un blog (la app aún no las muestra). |
| `add_bookmark` / `remove_bookmark` / `get_bookmarks` | Guardar blogs y wikis en los marcadores de la cuenta, quitarlos y listarlos. |
| `set_blog_categories` | Elegir las categorías de un blog (el autor o el staff). |
| `get_next_quiz` | Otro quiz de la comunidad para jugar después. |
| `get_blog_feed` / `get_following_blogs` | Lo último publicado en la comunidad, o solo de quien sigues. |
| `vote_story_poll` | Votar en la encuesta de una escena de una historia. |

## Usuarios (Comunidad)

| Función | Qué hace |
|---|---|
| `get_user_info` | El perfil de alguien en la comunidad. |
| `get_all_users` / `search_users` | Los miembros, o buscar por nombre. |
| `get_online_users` | Quién está en línea ahora. |
| `get_live_layer_users` | Quién está haciendo algo ahora (en línea, chateando, mirando blogs). |
| `get_banned_users` | Los miembros baneados. |
| `get_chatting_users` | Quién está chateando ahora. |
| `get_featured_users` | Los miembros destacados. |
| `get_visitors` | Quién ha visitado el perfil de la cuenta. |
| `get_blocked_users` | A quién ha bloqueado la cuenta. |
| `get_user_followers` / `get_user_following` | Los seguidores de alguien y a quién sigue. |
| `follow` / `unfollow` | Seguir o dejar de seguir. |
| `block` / `unblock` | Bloquear o desbloquear. |
| `get_wall_comments` / `comment_on_wall` | Leer o escribir en el muro de un perfil. |
| `delete_wall_comment` | Borrar un comentario del muro. |
| `get_wall_comment_replies` / `edit_wall_comment` | Las respuestas a un comentario del muro y editar uno tuyo. |
| `like_wall_comment` / `unlike_wall_comment` / `get_wall_comment_likes` | Me gusta en los comentarios del muro y quién los dio. |
| `edit_bio` | Cambiar la biografía de la cuenta en la comunidad. |
| `edit_profile` | Cambiar el nombre, la foto, la biografía, el fondo (color e imagen) y la galería del perfil. |
| `set_online_status` | El interruptor de «en línea» del perfil. |
| `get_achievements` | Los logros de un perfil: publicaciones, seguidores y tiempo en la comunidad. |

## Comunidad (Comunidad)

| Función | Qué hace |
|---|---|
| `check_in` / `play_lottery` | El check-in diario y su lotería (con el cliente global, la recompensa diaria). |
| `get_leaderboard` | El ranking (día, semana, reputación...). |
| `get_live_layer_detail` | Listado en directo detallado por tipo (`pages`, `blogs`, `quizzes`, `polls`, `commenting-blogs`, `voting-blogs`, `public-chats`, `public-live-chats`, `public-vv-chats`, `public-watching-videos`). |
| `get_notices` / `accept_notice` | Los avisos del staff para la cuenta y aceptarlos (por ejemplo, ser curador). |
| `get_notifications_page` | Las notificaciones de la cuenta (me gusta, comentarios, seguidores...), por páginas. |
| `mark_notifications_read` | Marcar todas las notificaciones como leídas. |
| `delete_notification` / `clear_notifications` | Borrar una notificación o todas. |
| `report` | Reportar algo al staff (un perfil, blog, wiki, comentario, mensaje, chat o archivo). |
| `get_official_guidelines` | Las normas de AltAmino para todas las comunidades. |
| `get_my_status` | Cómo está la cuenta en la comunidad: check-in de hoy, racha, lotería y, si es del staff, lo pendiente. |
| `get_check_in_stats` / `get_check_in_history` | La racha de check-in de un miembro y el historial de la cuenta. |
| `repair_check_in` | Recuperar el último día sin check-in para no perder la racha (cuesta monedas). |
| `get_quick_access` / `add_to_quick_access` / `remove_from_quick_access` / `reorder_quick_access` | Los miembros favoritos (acceso rápido) de la cuenta. |
| `apply_avatar_frame` | Ponerte uno de tus marcos en la comunidad. |
| `get_avatar_frames` / `get_chat_bubbles` / `get_sticker_collections` | Los marcos, burbujas y stickers que tiene la cuenta. |
| `get_community_stats` | Los números de la comunidad (miembros, activos, publicaciones...). |
| `get_share_link` | El enlace para compartir un blog, una wiki, un chat o un perfil, como el botón de la app. |
| `get_staff_stats` | La actividad del staff en los últimos 7 días (solo staff). |
| `get_guidelines` | Las normas de la comunidad, las de la app. |
| `get_community_configuration` | La configuración de la comunidad (aspecto, módulos, páginas). |
| `get_shared_files` | Lo último de la carpeta compartida. |
| `get_shared_folders` / `get_shared_folder_stats` | Las carpetas de la carpeta compartida y cuántos archivos tiene. |
| `get_chat_bubble` / `get_avatar_frame` | El detalle de una burbuja o de un marco. |
| `get_community_stickers` | Los stickers compartidos por la comunidad. |
| `get_community_store_items` / `get_community_store_sections` | La tienda dentro de la comunidad. |
| `upload_media` | Igual que en el cliente: subir una imagen o un audio. |
| `upload_shared_files` / `get_shared_file` / `get_user_shared_files` | Subir imágenes a la carpeta compartida y ver un archivo o los de alguien. |
| `rename_shared_file` / `delete_shared_files` | Renombrar o borrar archivos propios (o cualquiera, el staff). |
| `like_shared_file` / `unlike_shared_file` / `get_shared_file_likes` | Me gusta en los archivos y quién los dio. |
| `get_shared_file_comments` / `comment_on_shared_file` / `delete_shared_file_comment` | Los comentarios de un archivo. |
| `get_shared_folder` / `get_folder_files` / `get_file_folders` | Una carpeta, sus archivos y en qué carpetas está un archivo. |
| `add_files_to_folder` | Meter o sacar archivos de una carpeta. |
| `get_sticker_collection` / `get_my_sticker_collections` | Una colección de stickers y las que hizo la cuenta. |
| `create_sticker_collection` / `edit_sticker_collection` / `delete_sticker_collection` | Crear, cambiar y borrar colecciones de stickers propias. |
| `activate_sticker_collection` | Usar una colección en los chats, o dejar de usarla. |
| `add_sticker` / `delete_stickers` | Añadir y borrar stickers de una colección propia. |
| `save_sticker` | Guardar un sticker ajeno en la colección personal (solo con Amino+). |
| `get_fan_club` / `get_fan_club_fans` / `get_my_fan_clubs` | El club de fans de alguien, sus fans y los clubs de la cuenta. |
| `subscribe_fan_club` / `set_fan_club_auto_renew` / `unsubscribe_fan_club` | Hacerse fan (cuesta monedas), la renovación y darse de baja. |
| `configure_my_fan_club` | Abrir o cerrar el club propio y cambiar su precio. |
| `buy_store_item` / `get_recommended_store_items` | Comprar en la tienda de la comunidad (gasta monedas) y cosas parecidas a una. |

## Lo propio de la app de AltAmino (Comunidad)

> [!NOTE]
> Funciones que la app de AltAmino añadió y que no están en el código publicado de su servidor. En
> el cliente global (`get_global_client`) van al perfil global.

| Función | Qué hace |
|---|---|
| `get_cosmetics` | Los cosméticos de la cuenta: color del nombre, efecto de perfil y el catálogo de efectos. |
| `set_name_color` | Cambiar el color del nombre (uno, o dos para un degradado); `None` lo quita. |
| `set_profile_effect` / `buy_profile_effect` | Poner o quitar un efecto en el perfil y comprar los de la tienda (gasta monedas). |
| `get_title_colors` / `set_title_color` | El color del nombre de quien tiene un título (staff). |
| `get_profile_badges` / `select_profile_badge` | Las insignias de la cuenta y cuál se ve en el perfil (globales). |
| `get_personas` / `get_persona` | Los personajes de chat (de rol) de la cuenta (hasta 20). |
| `create_persona` / `edit_persona` / `delete_persona` | Crear, cambiar y borrar un personaje: nombre, descripción, ficha, foto y wiki. |
| `send_message_as_persona` | Hablar como un personaje, en chats privados o con el modo RPG. |
| `set_rpg_mode` | Activar o quitar el modo RPG de un chat (su anfitrión). |
| `get_profile_note` / `set_profile_note` | La nota del perfil (como un estado), con borde dorado y horas hasta que se borra. |
| `get_profile_music` | La canción de un perfil (AltAmino aún no deja elegirla). |
| `send_view_once` | Mandar una imagen o un vídeo que se abre una sola vez (solo en chats de dos). |
| `open_view_once` / `preview_view_once` | Abrir uno recibido (una vez) o ver uno propio sin gastarlo. |
| `get_cosmetic_roles` / `create_cosmetic_role` / `edit_cosmetic_role` / `delete_cosmetic_role` | Los roles cosméticos del staff: solo cambian el color del nombre, no dan poderes. |
| `set_member_cosmetic_roles` | Dar a un miembro sus roles cosméticos (hasta 5). |

Los roles cosméticos ya están en la app, pero hoy el servidor contesta `UnsupportedService` («It
will be implemented later»): zarpa ya los tiene listos para cuando AltAmino los active.

## Moderación (Comunidad, staff)

| Función | Qué hace |
|---|---|
| `warn` / `strike` | Una advertencia, o advertencia con silencio (strike). |
| `get_warn_templates` / `get_strike_templates` | Los motivos predefinidos. |
| `ban_user` / `unban_user` | Banear o quitar el baneo. |
| `hide` / `unhide` | Ocultar o mostrar un perfil, blog, wiki o chat. |
| `feature` / `unfeature` | Destacar o quitar de destacados. |
| `edit_titles` | Los títulos de un perfil. |
| `moderation_history` | El historial de moderación de algo. |
| `get_reports_page` | Los reportes de la comunidad (pendientes o revisados), por páginas. |
| `get_join_requests` | Las solicitudes pendientes para unirse a la comunidad (solo líderes). |
| `get_invite_links` / `create_invite_link` / `delete_invite_link` | Ver, crear y borrar enlaces de invitación a la comunidad (solo líderes). |
| `get_wiki_submissions` / `accept_wiki_request` / `reject_wiki_request` | Las wikis pendientes. |
| `submit_to_wiki` | Mandar una wiki a revisión. |
| `create_wiki_category` / `create_shared_folder` | Categorías de wiki y carpetas compartidas. |
| `edit_wiki_category` / `delete_wiki_category` | Cambiar o borrar una categoría del catálogo. |
| `get_wiki_submission` | Una solicitud para entrar en el catálogo, por su ID. |
| `remove_from_catalog` | Sacar entradas del catálogo (la wiki original de su autor se queda). |
| `create_blog_category` / `edit_blog_category` / `delete_blog_category` | Crear, cambiar (u ocultar) y borrar categorías de blogs (solo líderes). |
| `reorder_blog_categories` | Ordenar las categorías de blogs (solo líderes). |
| `get_report_logs` / `resolve_reports` | Todos los reportes de algo y cerrarlos (resueltos o descartados). |
| `admin_action` | Cualquier acción de moderación por su código (la usan `hide`, `feature`...). |
| `move_blog_to_category` | Mover un blog a otra categoría. |
| `set_best_quiz` | Poner o quitar un quiz de los mejores. |
| `reorder_featured_blogs` / `reorder_featured_users` | Ordenar los blogs y los miembros destacados. |
| `reorder_catalog_categories` / `reorder_catalog_wikis` | Ordenar las categorías del catálogo y las entradas de una categoría. |
| `move_catalog_wikis` / `remove_from_category` | Mover entradas del catálogo a otra categoría o sacarlas de una. |
| `edit_shared_folder` / `delete_shared_folder` / `reorder_shared_folders` | Cambiar, borrar y ordenar las carpetas de la carpeta compartida. |
| `grant_fan_club` / `revoke_fan_club` | Dar o quitar un club de fans a un miembro (solo líderes). |
| `approve_join_request` / `reject_join_request` | Aceptar o rechazar una solicitud para unirse. |
| `get_message_templates` | Textos listos para los mensajes del staff. |
| `cancel_role_invite` | Retirar una invitación a líder, curador o agente sin responder. |
| `reorder_store_stickers` / `remove_store_stickers` | Ordenar o quitar los paquetes de stickers de la tienda de la comunidad. |

## Gestión de la comunidad (Comunidad, ACM)

| Función | Qué hace |
|---|---|
| `create_community` / `edit_community` / `delete_community` | Crear, cambiar o borrar una comunidad. |
| `promote_user` / `unpromote_user` | Dar o quitar un rango del staff. |
| `get_moderated_communities` | Las comunidades donde la cuenta es líder o agente. |
| `get_acm_banned_users` | Los miembros baneados, como los muestra el ACM (líderes y agentes). |
| `get_theme_pack` | El tema de la comunidad (imagen, revisión y color). |
| `upload_theme_pack` | Sube un paquete de tema (el zip de la app) y da su enlace, para `edit_community` (líderes). |
| `get_modules_schema` / `edit_modules` | Los módulos de la comunidad (blogs, chats, catálogo...) y encenderlos, apagarlos o ajustarlos. |
| `edit_navigation` | El menú lateral y las pestañas de la portada. |
| `add_page` / `remove_page` | Páginas propias para el menú (un enlace a un blog, un chat, una web...). |
| `get_min_info` | La comunidad con solo sus datos básicos. |
| `get_main_topics` / `set_main_topics` / `suggest_topics` | Las categorías principales de la comunidad y etiquetas sugeridas. |
| `edit_settings` | Cambiar los ajustes como la app ACM: nombre, icono, descripción, tipo de entrada... |
| `get_external_sources` / `get_external_source` / `add_external_source` / `remove_external_source` | Fuentes externas (YouTube, Reddit, RSS) cuyas novedades se publican en la comunidad. |
| `remove_kindred_community` / `reorder_kindred_communities` | Quitar u ordenar las comunidades amigas (la elección de los líderes). |
| `get_review_requests` / `request_review` / `get_listing_alert` | Pedir que la comunidad vuelva a salir en la lista, y ver las peticiones. |
| `check_push` / `get_push_tasks` / `get_push_task` / `send_push` / `cancel_push` | Avisos push a los móviles de los miembros: comprobar, ver, mandar y cancelar. |

## Listas largas

Las funciones de listas dan una página (25 por defecto). Para recorrer una lista entera, usa
`paginate`: sirve con las que tienen `start` y `size` (miembros, chats, ranking, búsquedas...)
y con las `*_page`, que traen el token de la página siguiente.

```python
from zarpa import paginate

async for usuario in paginate(sub.get_all_users, size=100, limit=500):
    print(usuario.nickname)

#todo el historial de un chat, con una pausa de medio segundo entre páginas
async for mensaje in paginate(sub.get_chat_messages_page, chat_id, size=100, delay=0.5):
    print(mensaje.content)
```

- `limit`: cuántos elementos como mucho (sin él, todos).
- `delay`: segundos de pausa entre páginas, para no saturar a AltAmino.

Con el cliente síncrono, `paginate_sync` y un `for` normal.

## Websocket

Las acciones en tiempo real se mandan por el websocket con el cliente de la cuenta (`client.`), con
el ID del chat y el de la comunidad. Lo que responde el servidor se escucha como un evento: ver
[Eventos y comandos](eventos.md#acciones-en-tiempo-real).

| Función | Qué hace |
|---|---|
| `online` | Aparecer en línea (conectado) en la comunidad. |
| `typing` / `stop_typing` | Mostrar «escribiendo...» en un chat, o dejar de mostrarlo. |
| `recording` / `stop_recording` | Mostrar «grabando audio...» en un chat, o dejar de mostrarlo. |
| `browsing_blogs` | Aparecer en la lista de quien está viendo un blog o un quiz. |
| `browsing_leader_boards` | Aparecer en la lista de quien está viendo el ranking. |
| `open_chat` / `close_chat` | Avisar de que la cuenta tiene un chat abierto en pantalla, o lo cerró. |
| `mark_chat_read` | Marcar un chat como leído sin pasar por la API. |
| `join_live_chat` / `leave_live_chat` | Entrar en la sala en directo de un chat (llamada de voz, vídeo o proyección), como presentador o espectador, y salir. |
| `get_live_users` | Quién está en la sala en directo de un chat. |
| `fetch_live_channel` | Pedir el canal de audio y vídeo de la sala (llega como `live_channel`). |
| `start_screening_room` | Abrir una sala de proyección en un chat y ser su presentador. |
| `set_screening_playlist` / `get_screening_playlist` | Poner o pedir la lista de vídeos de la sala de proyección (YouTube). |
| `request_to_speak` | Pedir la palabra (levantar la mano) en una sala. |
| `approve_speaker` / `reject_speaker` | Dar la palabra a alguien de la cola, o sacarlo de ella (o retirar la propia). |
| `clear_speak_requests` | Vaciar la cola de quien pide la palabra. |
| `remove_presenter` | Quitar la presentación a alguien (pasa a espectador). |
| `create_socket_event` / `ws_send` / `call` | Mandar por el websocket un mensaje en bruto, para lo que no tiene función. |

---

<div align="center">

[← Eventos y comandos](eventos.md) · [Índice](README.md) · [Errores →](errores.md)

</div>
