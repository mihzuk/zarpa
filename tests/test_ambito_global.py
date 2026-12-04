"""El ámbito global (client.get_global_client()) y las funciones que completan las rutas del servidor."""

import unittest

from tests.ayudantes import modulo
from zarpa import AsyncClient
from zarpa.api._async.communities import GlobalCommunitiesModule
from zarpa.api._async.sub.altacm import AltACMModule
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.sub.chats import CommunityChatsModule
from zarpa.api._async.sub.community import CommunityModule
from zarpa.api._async.sub.users import CommunityUsersModule
from zarpa.clients.client import Client
from zarpa.utils.requester import global_scope


def llamadas(m):
    return [(metodo, ruta) for metodo, ruta, _ in m.req.llamadas]


class PruebasAmbito(unittest.TestCase):
    def test_la_comunidad_0_es_global(self):
        self.assertEqual(global_scope("/x0/s/chat/thread/c1/message"), "/g/s/chat/thread/c1/message")
        self.assertEqual(global_scope("/x0/s?x=1"), "/g/s?x=1")
        self.assertEqual(global_scope("/x0/s"), "/g/s")
        self.assertEqual(global_scope("/x302/s/chat/thread"), "/x302/s/chat/thread")
        self.assertEqual(global_scope("/x0/sx"), "/x0/sx")
        self.assertEqual(global_scope("/g/s/blog"), "/g/s/blog")

    def test_clientes_globales(self):
        for clase in (AsyncClient, Client):
            cliente = clase(deviceId="19" + "0" * 80, socket_enable=False)
            glob = cliente.get_global_client()
            self.assertEqual(glob.comId, 0)
            self.assertTrue(glob.is_global)
            self.assertFalse(cliente.get_community_client(302).is_global)
            self.assertEqual(cliente.get_community_client("0").comId, "0")


class PruebasFuncionesEnGlobal(unittest.IsolatedAsyncioTestCase):
    async def test_el_muro_global_se_lee_en_g_comment(self):
        usuarios = modulo(CommunityUsersModule, {"commentList": []}, com_id=0)
        await usuarios.get_wall_comments("u1")
        com = modulo(CommunityUsersModule, {"commentList": []})
        await com.get_wall_comments("u1")
        self.assertEqual(llamadas(usuarios), [("GET", "/x0/s/user-profile/u1/g-comment?sort=newest&start=0&size=25")])
        self.assertEqual(llamadas(com), [("GET", "/x123/s/user-profile/u1/comment?sort=newest&start=0&size=25")])

    async def test_check_in_global_es_la_recompensa_diaria(self):
        glob = modulo(CommunityModule, com_id=0)
        await glob.check_in()
        com = modulo(CommunityModule)
        await com.check_in()
        await com.check_in(comId=0)
        self.assertEqual(llamadas(glob), [("POST", "/g/s/wallet/daily-reward")])
        self.assertEqual(llamadas(com), [("POST", "/x123/s/check-in"), ("POST", "/x123/s/check-in")])


class PruebasRutasNuevas(unittest.IsolatedAsyncioTestCase):
    async def test_propinas_a_wikis(self):
        blogs = modulo(CommunityBlogsModule, {"tippedUserList": [{"uid": "u1"}]})
        await blogs.tip_wiki("w1", 3)
        self.assertEqual(await blogs.get_wiki_tippers("w1"), [{"uid": "u1"}])
        self.assertEqual(llamadas(blogs), [("POST", "/x123/s/tipping"), ("GET", "/x123/s/item/w1/tipping/tipped-users-summary?start=0&size=25")])
        datos = blogs.req.llamadas[0][2]
        self.assertEqual((datos["objectId"], datos["objectType"], datos["coins"]), ("w1", 2, 3))
        self.assertIn("transactionId", datos["tippingContext"])

    async def test_chats_destacados(self):
        chats = modulo(CommunityChatsModule, {"threadList": [{"threadId": "c1"}]})
        self.assertEqual([c.chatId for c in await chats.get_featured_live_chats()], ["c1"])
        self.assertEqual(llamadas(chats), [("GET", "/x123/s/live-layer/speed-dial-public?v=2&size=5")])

    async def test_baneados_del_acm(self):
        acm = modulo(AltACMModule, {"userProfileList": [{"uid": "u1"}], "userProfileCount": 1})
        self.assertEqual([u.userId for u in await acm.get_acm_banned_users()], ["u1"])
        self.assertEqual(llamadas(acm), [("GET", "/altacm/s/community/x123/user/banned?start=0&size=25")])

    async def test_comunidades_globales(self):
        g = modulo(GlobalCommunitiesModule, {"communityList": [{"ndcId": 1}], "resultList": [{"refObject": {"ndcId": 2}}],
                                             "supportedLanguages": ["es"], "blog": {"blogId": "b1"}})
        self.assertEqual([c.comId for c in await g.get_selected_communities()], [1])
        self.assertEqual([c.comId for c in await g.search_communities_by_amino_id("mine craft")], [2])
        self.assertEqual(await g.get_supported_languages(), ["es"])
        self.assertEqual(await g.get_announcement("b1"), {"blogId": "b1"})
        self.assertEqual(llamadas(g), [
            ("GET", "/g/s/topic/0/feed/topic?moduleId=selected&start=0&size=15"),
            ("GET", "/g/s/search/amino-id-and-link?q=mine%20craft&start=0&size=25"),
            ("GET", "/g/s/community-collection/supported-languages"),
            ("GET", "/g/s/announcement/b1"),
        ])


if __name__ == "__main__":
    unittest.main()
