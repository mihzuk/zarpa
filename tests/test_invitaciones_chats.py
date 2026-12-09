"""Las invitaciones a chats: la lista de todas las comunidades y la de una, en asíncrono y síncrono."""
import unittest

from tests.ayudantes import ambos, hacer
from zarpa.api._async.chats import GlobalChatsModule
from zarpa.api._async.sub.chats import CommunityChatsModule

LISTA = {"threadList": [
    {"threadId": "c1", "ndcId": 302, "membershipStatus": 2, "author": {"uid": "anfitrion"}},
    {"threadId": "c2", "ndcId": 150, "membershipStatus": 1},
    {"threadId": "c3", "ndcId": 0, "membershipStatus": 2},
]}


class PruebasInvitacionesChats(unittest.TestCase):
    def test_recientes_de_todas_las_comunidades(self):
        for m in ambos(GlobalChatsModule, LISTA):
            chats = hacer(m.get_recent_chats(5, 50))
            self.assertEqual([(c.chatId, c.comId) for c in chats], [("c1", 302), ("c2", 150), ("c3", 0)])
            self.assertEqual(m.req.llamadas[0][:2], ("GET", "/g/s/chat/thread?type=recent&start=5&size=50"))

    def test_invitaciones_de_todas_las_comunidades(self):
        for m in ambos(GlobalChatsModule, LISTA):
            invitaciones = hacer(m.get_chat_invitations())
            self.assertEqual([c.chatId for c in invitaciones], ["c1", "c3"])
            self.assertEqual(invitaciones[0].author.userId, "anfitrion")
            self.assertEqual(m.req.llamadas[0][1], "/g/s/chat/thread?type=recent&start=0&size=100")

    def test_invitaciones_de_una_comunidad(self):
        for m in ambos(CommunityChatsModule, LISTA, com_id=302):
            self.assertEqual([c.chatId for c in hacer(m.get_chat_invitations(size=30))], ["c1", "c3"])
            self.assertEqual(m.req.llamadas[0][1], "/x302/s/chat/thread?type=joined-me&start=0&size=30")

    def test_sin_lista(self):
        for m in ambos(GlobalChatsModule, {}):
            self.assertEqual(hacer(m.get_chat_invitations()), [])


if __name__ == "__main__":
    unittest.main()
