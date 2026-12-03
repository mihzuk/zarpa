"""Lecturas de la comunidad (probadas en vivo): en línea, seguidores, notificaciones, reportes,
marcos, burbujas y stickers. Aquí se comprueba qué ruta pide cada una y qué devuelve."""

import unittest

from tests.ayudantes import modulo
from zarpa import paginate
from zarpa.api._async.sub.adm import CommunityAdminModule
from zarpa.api._async.sub.community import CommunityModule
from zarpa.api._async.sub.users import CommunityUsersModule


class PruebasUsuarios(unittest.IsolatedAsyncioTestCase):
    async def test_en_linea_seguidores_y_seguidos(self):
        usuarios = modulo(CommunityUsersModule, {"userProfileList": [{"uid": "u1"}, {"uid": "u2"}]})
        self.assertEqual([u.userId for u in await usuarios.get_online_users(size=2)], ["u1", "u2"])
        await usuarios.get_user_followers("yo", start=5, size=10)
        await usuarios.get_user_following("yo")
        rutas = [r for _, r, _ in usuarios.req.llamadas]
        self.assertEqual(rutas, [
            "/x123/s/live-layer?topic=ndtopic:x123:online-members&start=0&size=2",
            "/x123/s/user-profile/yo/member?start=5&size=10",
            "/x123/s/user-profile/yo/joined?start=0&size=25",
        ])

    async def test_sin_lista(self):
        self.assertEqual(await modulo(CommunityUsersModule, {}).get_online_users(), [])


class PruebasComunidad(unittest.IsolatedAsyncioTestCase):
    async def test_notificaciones_por_paginas(self):
        comunidad = modulo(CommunityModule, {"notificationList": [{"notificationId": "n1"}], "paging": {"nextPageToken": "t"}})
        pagina = await comunidad.get_notifications_page(size=1)
        self.assertEqual(([n["notificationId"] for n in pagina], pagina.next_page_token), (["n1"], "t"))
        await comunidad.get_notifications_page(size=1, pageToken="t")
        self.assertEqual(comunidad.req.llamadas[1][1], "/x123/s/notification?pagingType=t&size=1&pageToken=t")

    async def test_marcos_burbujas_y_stickers(self):
        comunidad = modulo(CommunityModule, {"avatarFrameList": [{"frameId": "f"}], "chatBubbleList": [{"bubbleId": "b"}],
                                              "stickerCollectionList": [{"collectionId": "s"}]})
        self.assertEqual(await comunidad.get_avatar_frames(), [{"frameId": "f"}])
        self.assertEqual(await comunidad.get_chat_bubbles(), [{"bubbleId": "b"}])
        self.assertEqual(await comunidad.get_sticker_collections(), [{"collectionId": "s"}])
        self.assertEqual([r.split("?")[0] for _, r, _ in comunidad.req.llamadas],
                         ["/x123/s/avatar-frame", "/x123/s/chat/chat-bubble", "/x123/s/sticker-collection"])


class PruebasReportes(unittest.IsolatedAsyncioTestCase):
    async def test_reportes_se_recorren_con_paginate(self):
        staff = modulo(CommunityAdminModule, {"flagList": [{"flagId": "x"}], "paging": {}})
        reportes = [r async for r in paginate(staff.get_reports_page, size=10)]
        self.assertEqual(reportes, [{"flagId": "x"}])
        self.assertEqual(staff.req.llamadas[0][1], "/x123/s/flag?size=10&status=pending&type=all&pagingType=t")


if __name__ == "__main__":
    unittest.main()
