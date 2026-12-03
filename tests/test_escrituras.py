"""Escrituras en chats y notificaciones (probadas en vivo en un chat de pruebas): invitar,
editar, fondo, burbuja y marcar notificaciones como leídas. Aquí se comprueba qué ruta y qué
datos manda cada una."""

import unittest

from tests.ayudantes import modulo
from zarpa.api._async.sub.adm import CommunityAdminModule
from zarpa.api._async.sub.chats import CommunityChatsModule
from zarpa.api._async.sub.community import CommunityModule


class PruebasChats(unittest.IsolatedAsyncioTestCase):
    async def test_invitar(self):
        chats = modulo(CommunityChatsModule, {})
        await chats.invite_to_chat("c1", ["u1", "u2"])
        metodo, ruta, datos = chats.req.llamadas[0]
        self.assertEqual((metodo, ruta, datos["uids"]), ("POST", "/x123/s/chat/thread/c1/member/invite", ["u1", "u2"]))

    async def test_editar_solo_manda_lo_que_cambia(self):
        chats = modulo(CommunityChatsModule, {"thread": {"threadId": "c1", "title": "Nuevo"}})
        chat = await chats.edit_chat("c1", title="Nuevo", announcement="", pinAnnouncement=False)
        self.assertEqual(chat.chatId, "c1")
        _, ruta, datos = chats.req.llamadas[0]
        self.assertEqual(ruta, "/x123/s/chat/thread/c1")
        self.assertEqual(sorted(datos), ["extensions", "timestamp", "title"])
        self.assertEqual(datos["extensions"], {"announcement": None, "pinAnnouncement": False})

    async def test_editar_conserva_el_anuncio(self):
        #AltAmino borra el anuncio si no se manda otra vez: se lee el chat y se reenvía
        chats = modulo(CommunityChatsModule, {"thread": {"threadId": "c1", "extensions": {"announcement": "Hola", "pinAnnouncement": True}}})
        await chats.edit_chat("c1", content="Texto", icon="https://img/i.jpg")
        (metodo1, ruta1, _), (_, _, datos) = chats.req.llamadas
        self.assertEqual((metodo1, ruta1), ("GET", "/x123/s/chat/thread/c1"))
        self.assertEqual(sorted(datos), ["content", "extensions", "icon", "timestamp"])
        self.assertEqual(datos["extensions"], {"announcement": "Hola", "pinAnnouncement": True})

    async def test_anuncio_nuevo_sin_fijar_mantiene_el_fijado(self):
        chats = modulo(CommunityChatsModule, {"thread": {"threadId": "c1", "extensions": {"pinAnnouncement": True}}})
        await chats.edit_chat("c1", announcement="Nuevo")
        self.assertEqual(chats.req.llamadas[-1][2]["extensions"], {"announcement": "Nuevo", "pinAnnouncement": True})

    async def test_fondo_y_burbuja(self):
        chats = modulo(CommunityChatsModule, {"thread": {"threadId": "c1"}})
        await chats.set_chat_background("c1", "https://img/f.jpg")
        await chats.apply_chat_bubble("c1", "b1")
        (_, ruta1, datos1), (_, ruta2, datos2) = chats.req.llamadas
        self.assertEqual(ruta1, "/x123/s/chat/thread/c1/member/yo/background")
        self.assertEqual(datos1["media"], [100, "https://img/f.jpg", None])
        self.assertEqual(ruta2, "/x123/s/chat/thread/apply-bubble")
        self.assertEqual((datos2["bubbleId"], datos2["threadId"], datos2["applyToAll"]), ("b1", "c1", 0))


class PruebasNotificaciones(unittest.IsolatedAsyncioTestCase):
    async def test_marcar_leidas(self):
        comunidad = modulo(CommunityModule, {})
        await comunidad.mark_notifications_read()
        self.assertEqual(comunidad.req.llamadas[0][:2], ("POST", "/x123/s/notification/checked"))


    async def test_marco(self):
        comunidad = modulo(CommunityModule, {})
        await comunidad.apply_avatar_frame("f1")
        metodo, ruta, datos = comunidad.req.llamadas[0]
        self.assertEqual((metodo, ruta, datos["frameId"], datos["applyToAll"]), ("POST", "/x123/s/avatar-frame/apply", "f1", 0))


class PruebasLideres(unittest.IsolatedAsyncioTestCase):
    async def test_solicitudes(self):
        staff = modulo(CommunityAdminModule, {"communityMembershipRequestList": [{"uid": "u1"}]})
        self.assertEqual(await staff.get_join_requests(size=5), [{"uid": "u1"}])
        self.assertEqual(staff.req.llamadas[0][1], "/x123/s/community/membership-request?status=pending&start=0&size=5")

    async def test_enlaces_de_invitacion(self):
        staff = modulo(CommunityAdminModule, {"communityInvitation": {"invitationId": "i1", "link": "l"},
                                              "communityInvitationList": [{"invitationId": "i1"}]})
        self.assertEqual((await staff.create_invite_link())["invitationId"], "i1")
        self.assertEqual(await staff.get_invite_links(), [{"invitationId": "i1"}])
        await staff.delete_invite_link("i1")
        self.assertEqual([(m, r.split("?")[0]) for m, r, _ in staff.req.llamadas], [
            ("POST", "/g/s-x123/community/invitation"),
            ("GET", "/g/s-x123/community/invitation"),
            ("DELETE", "/g/s-x123/community/invitation/i1"),
        ])

if __name__ == "__main__":
    unittest.main()
