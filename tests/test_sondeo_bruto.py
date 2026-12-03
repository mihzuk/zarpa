"""Lecturas encontradas con el sondeo bruto de rutas (#30), probadas en vivo."""

import unittest

from tests.ayudantes import modulo
from zarpa.api._async.communities import GlobalCommunitiesModule
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.sub.chats import CommunityChatsModule
from zarpa.api._async.sub.community import CommunityModule
from zarpa.api._async.sub.users import CommunityUsersModule


def rutas(m):
    return [r for _, r, _ in m.req.llamadas]


class PruebasBlogs(unittest.IsolatedAsyncioTestCase):
    async def test_busqueda_ocultos_categoria_y_likes(self):
        blogs = modulo(CommunityBlogsModule, {"blogList": [{"blogId": "b1"}], "userProfileList": [{"uid": "u1"}]})
        self.assertEqual([b.blogId for b in await blogs.search_blogs("hola mundo")], ["b1"])
        await blogs.get_hidden_blogs()
        await blogs.get_category_blogs("k1")
        self.assertEqual([u.userId for u in await blogs.get_blog_likes("b1")], ["u1"])
        await blogs.get_wiki_likes("w1")
        self.assertEqual([r.split("?")[0] for r in rutas(blogs)], [
            "/x123/s/blog", "/x123/s/feed/blog-disabled", "/x123/s/blog-category/k1/blog-list",
            "/x123/s/blog/b1/vote", "/x123/s/item/w1/vote"])
        self.assertIn("type=search&q=hola%20mundo", rutas(blogs)[0])


class PruebasUsuariosChatsYComunidad(unittest.IsolatedAsyncioTestCase):
    async def test_baneados_y_capas(self):
        usuarios = modulo(CommunityUsersModule, {"userProfileList": [{"uid": "u1"}]})
        self.assertEqual([u.userId for u in await usuarios.get_banned_users()], ["u1"])
        await usuarios.get_live_layer_users("users-browsing-blogs")
        self.assertIn("type=banned", rutas(usuarios)[0])
        self.assertIn("topic=ndtopic:x123:users-browsing-blogs", rutas(usuarios)[1])

    async def test_reputacion_de_chat(self):
        chats = modulo(CommunityChatsModule, {"api:statuscode": 0, "totalReputation": 5})
        self.assertEqual(await chats.get_chat_reputation("c1"), {"totalReputation": 5})

    async def test_staff_normas_y_configuracion(self):
        comunidad = modulo(CommunityModule, {"userProfileList": [{"uid": "u1"}], "communityGuideline": {"content": "Normas"},
                                             "configuration": {"general": {}}})
        self.assertEqual([u.userId for u in await comunidad.get_staff_stats()], ["u1"])
        self.assertEqual((await comunidad.get_guidelines())["content"], "Normas")
        self.assertEqual(await comunidad.get_community_configuration(), {"general": {}})


class PruebasGlobales(unittest.IsolatedAsyncioTestCase):
    async def test_comunidades_blogs_anuncios_y_tienda(self):
        g = modulo(GlobalCommunitiesModule, {"communityList": [{"ndcId": 1}], "blogList": [{"blogId": "b"}],
                                             "reminderCheckResultInCommunities": {"302": {"hasCheckInToday": True}},
                                             "storeItemList": [{"refObjectId": "f"}]})
        self.assertEqual(len(await g.search_communities("mine craft")), 1)
        await g.get_suggested_communities()
        await g.get_trending_communities()
        self.assertEqual(await g.get_trending_blogs(), [{"blogId": "b"}])
        self.assertEqual(await g.get_announcements(), [{"blogId": "b"}])
        self.assertTrue((await g.get_reminders([302, 150]))["302"]["hasCheckInToday"])
        self.assertEqual(await g.get_store_items("chat-bubble"), [{"refObjectId": "f"}])
        r = rutas(g)
        self.assertIn("q=mine%20craft", r[0])
        self.assertIn("ndcIds=302,150", r[5])
        self.assertIn("sectionGroupId=chat-bubble", r[6])


if __name__ == "__main__":
    unittest.main()
