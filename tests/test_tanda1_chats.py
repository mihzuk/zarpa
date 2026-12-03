"""Tanda 1 del plan (#37): chats. Todo probado en vivo en un chat de pruebas borrado al terminar;
aquí, qué ruta y qué datos manda cada función y cómo lee la respuesta."""

import unittest

from tests.ayudantes import modulo
from zarpa.api._async.sub.chats import CommunityChatsModule


def llamadas(m):
    return [(metodo, ruta) for metodo, ruta, _ in m.req.llamadas]


class PruebasMensajes(unittest.IsolatedAsyncioTestCase):
    async def test_leer_y_editar_un_mensaje(self):
        chats = modulo(CommunityChatsModule, {"message": {"messageId": "m1", "content": "editado"}})
        self.assertEqual((await chats.get_message("c1", "m1")).messageId, "m1")
        self.assertEqual((await chats.edit_message("c1", "m1", "editado")).content, "editado")
        self.assertEqual(llamadas(chats), [("GET", "/x123/s/chat/thread/c1/message/m1"), ("POST", "/x123/s/chat/thread/c1/message/m1")])
        self.assertEqual(chats.req.llamadas[1][2]["content"], "editado")

    async def test_marcar_como_leido(self):
        chats = modulo(CommunityChatsModule, {})
        await chats.mark_as_read("c1", "m1", "2026-12-03T00:00:00Z")
        self.assertEqual(llamadas(chats), [("POST", "/x123/s/chat/thread/c1/mark-as-read")])
        self.assertEqual(chats.req.llamadas[0][2]["messageId"], "m1")
        self.assertEqual(chats.req.llamadas[0][2]["createdTime"], "2026-12-03T00:00:00Z")


class PruebasReacciones(unittest.IsolatedAsyncioTestCase):
    async def test_poner_cambiar_y_quitar(self):
        lista = [{"key": "emoji:😺", "kind": "emoji", "value": "😺", "count": 1, "selected": True}]
        chats = modulo(CommunityChatsModule, {"reactionList": lista})
        self.assertEqual(await chats.get_reactions("c1", "m1"), lista)
        self.assertEqual(await chats.add_reaction("c1", "m1", "😺"), lista)
        await chats.add_reaction("c1", "m1", "s1", kind="sticker", replace=True)
        await chats.remove_reaction("c1", "m1", "😺")
        ruta = "/x123/s/chat/thread/c1/message/m1/reaction"
        self.assertEqual(llamadas(chats)[:3], [("GET", ruta), ("POST", ruta), ("PUT", ruta)])
        self.assertEqual(chats.req.llamadas[1][2], {"kind": "emoji", "value": "😺"})
        self.assertEqual(chats.req.llamadas[2][2], {"kind": "sticker", "value": "s1"})
        self.assertEqual(llamadas(chats)[3], ("DELETE", ruta + "/emoji%3A%F0%9F%98%BA"))

    async def test_sin_reacciones(self):
        chats = modulo(CommunityChatsModule, {})
        self.assertEqual(await chats.get_reactions("c1", "m1"), [])


class PruebasAjustesDelChat(unittest.IsolatedAsyncioTestCase):
    async def test_silenciar(self):
        chats = modulo(CommunityChatsModule, {})
        await chats.mute_chat("c1")
        await chats.mute_chat("c1", False)
        self.assertEqual(llamadas(chats)[0], ("POST", "/x123/s/chat/thread/c1/member/yo/alert"))
        self.assertEqual([d["alertOption"] for _, _, d in chats.req.llamadas], [2, 1])

    async def test_fijar_e_invitar(self):
        chats = modulo(CommunityChatsModule, {})
        await chats.pin_chat("c1")
        await chats.pin_chat("c1", False)
        await chats.set_members_can_invite("c1", False)
        await chats.set_members_can_invite("c1")
        self.assertEqual([r for _, r in llamadas(chats)], [
            "/x123/s/chat/thread/c1/pin",
            "/x123/s/chat/thread/c1/unpin",
            "/x123/s/chat/thread/c1/members-can-invite/disable",
            "/x123/s/chat/thread/c1/members-can-invite/enable",
        ])

    async def test_coanfitriones(self):
        chats = modulo(CommunityChatsModule, {"userProfileList": [{"uid": "u1"}]})
        self.assertEqual([u.userId for u in await chats.get_co_hosts("c1")], ["u1"])
        self.assertEqual(llamadas(chats), [("GET", "/x123/s/chat/thread/c1/co-host?start=0&size=25")])


class PruebasPropinas(unittest.IsolatedAsyncioTestCase):
    async def test_dar_y_ver_quien_dio(self):
        chats = modulo(CommunityChatsModule, {"tippedUserList": [{"tippedCoins": 1}]})
        await chats.tip_chat("c1", 1)
        self.assertEqual(await chats.get_chat_tippers("c1"), [{"tippedCoins": 1}])
        self.assertEqual(llamadas(chats)[0], ("POST", "/x123/s/chat/thread/c1/tipping"))
        datos = chats.req.llamadas[0][2]
        self.assertEqual(datos["coins"], 1)
        self.assertTrue(datos["tippingContext"]["transactionId"])
        self.assertEqual(llamadas(chats)[1][1], "/x123/s/chat/thread/c1/tipping/tipped-users?start=0&size=25")


class PruebasBusquedas(unittest.IsolatedAsyncioTestCase):
    async def test_mis_chats(self):
        chats = modulo(CommunityChatsModule, {"threadList": [{"threadId": "c1"}]})
        self.assertEqual([c.chatId for c in await chats.search_my_chats("hola mundo")], ["c1"])
        self.assertEqual(llamadas(chats)[0][1], "/x123/s/chat/thread/search?q=hola%20mundo&start=0&size=25")

    async def test_publicos_vienen_envueltos(self):
        chats = modulo(CommunityChatsModule, {"threadListWrapper": {"threadList": [{"threadId": "c2"}]}})
        self.assertEqual([c.chatId for c in await chats.search_public_chats("chat")], ["c2"])
        self.assertEqual(llamadas(chats)[0][1], "/x123/s/chat/thread/explore/search?q=chat&size=25")

    async def test_activos(self):
        chats = modulo(CommunityChatsModule, {"threadList": [{"threadId": "c3"}]})
        self.assertEqual([c.chatId for c in await chats.get_active_public_chats()], ["c3"])
        self.assertEqual(llamadas(chats)[0][1], "/x123/s/live-layer/public-chats?start=0&size=20")
        vacio = modulo(CommunityChatsModule, {})
        self.assertEqual(await vacio.search_public_chats("x"), [])
