"""Lecturas de la auditoría (#30), probadas en vivo: qué ruta pide cada una y qué devuelve."""

import unittest

from tests.ayudantes import modulo
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.sub.chats import CommunityChatsModule
from zarpa.api._async.sub.community import CommunityModule
from zarpa.api._async.sub.users import CommunityUsersModule
from zarpa.api._async.users import GlobalUsersModule


def rutas(m):
    return [r for _, r, _ in m.req.llamadas]


class PruebasBlogsYWikis(unittest.IsolatedAsyncioTestCase):
    async def test_comentarios_y_respuestas(self):
        blogs = modulo(CommunityBlogsModule, {"commentList": [{"commentId": "c1", "content": "hola"}]})
        comentarios = await blogs.get_blog_comments("b1", size=5)
        self.assertEqual([c.content for c in comentarios], ["hola"])
        await blogs.get_blog_comments("b1", parentId="c1")
        self.assertEqual(rutas(blogs), ["/x123/s/blog/b1/comment?sort=newest&start=0&size=5",
                                        "/x123/s/blog/b1/comment?sort=newest&start=0&size=25&parentId=c1"])

    async def test_wikis(self):
        blogs = modulo(CommunityBlogsModule, {"itemList": [{"itemId": "w1"}], "item": {"itemId": "w1"}, "commentList": []})
        self.assertEqual(await blogs.get_wikis(), [{"itemId": "w1"}])
        self.assertEqual(await blogs.get_user_wikis("u1"), [{"itemId": "w1"}])
        self.assertEqual(await blogs.get_wiki_info("w1"), {"itemId": "w1"})
        self.assertEqual(await blogs.get_wiki_comments("w1"), [])
        self.assertEqual([r.split("?")[0] for r in rutas(blogs)], ["/x123/s/item", "/x123/s/item", "/x123/s/item/w1", "/x123/s/item/w1/comment"])
        self.assertIn("type=user-all&uid=u1", rutas(blogs)[1])

    async def test_historias_y_categorias(self):
        blogs = modulo(CommunityBlogsModule, {"blogList": [{"blogId": "s1"}], "blogCategoryList": [{"categoryId": "k"}]})
        self.assertEqual([h.blogId for h in await blogs.get_stories()], ["s1"])
        self.assertEqual(await blogs.get_blog_categories(), [{"categoryId": "k"}])


class PruebasChatsYUsuarios(unittest.IsolatedAsyncioTestCase):
    async def test_chats_publicos(self):
        chats = modulo(CommunityChatsModule, {"threadList": [{"threadId": "c1"}]})
        self.assertEqual([c.chatId for c in await chats.get_public_chats()], ["c1"])
        self.assertIn("type=public-all", rutas(chats)[0])

    async def test_listas_de_usuarios(self):
        usuarios = modulo(CommunityUsersModule, {"visitors": [{"visitTime": "t"}], "userProfileList": [{"uid": "u1"}]})
        self.assertEqual(await usuarios.get_visitors(), [{"visitTime": "t"}])
        self.assertEqual([u.userId for u in await usuarios.get_blocked_users()], ["u1"])
        await usuarios.get_featured_users()
        await usuarios.get_chatting_users()
        self.assertEqual(rutas(usuarios)[0], "/x123/s/user-profile/yo/visitors?start=0&size=25")
        self.assertEqual(rutas(usuarios)[1].split("?")[0], "/x123/s/block")
        self.assertIn("type=featured", rutas(usuarios)[2])
        self.assertIn("users-chatting", rutas(usuarios)[3])

    async def test_sin_listas(self):
        usuarios = modulo(CommunityUsersModule, {})
        self.assertEqual(await usuarios.get_visitors(), [])
        self.assertEqual(await usuarios.get_chatting_users(), [])


class PruebasComunidadYGlobal(unittest.IsolatedAsyncioTestCase):
    async def test_estadisticas_y_carpeta(self):
        comunidad = modulo(CommunityModule, {"communityStats": {"totalMembers": 9}, "fileList": []})
        self.assertEqual((await comunidad.get_community_stats())["totalMembers"], 9)
        self.assertEqual(await comunidad.get_shared_files(), [])

    async def test_perfil_global_y_monedas(self):
        globales = modulo(GlobalUsersModule, {"userProfile": {"uid": "u1"}, "coinHistoryList": [{"changedCoins": 5}]})
        self.assertEqual((await globales.get_global_user_info("u1")).userId, "u1")
        self.assertEqual(await globales.get_coin_history(), [{"changedCoins": 5}])
        self.assertEqual(rutas(globales), ["/g/s/user-profile/u1", "/g/s/wallet/coin/history?start=0&size=25"])


if __name__ == "__main__":
    unittest.main()
