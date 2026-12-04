"""Los objetos de respuesta se leen también como el diccionario del que salen (compatibilidad)."""

import unittest
from collections.abc import Mapping

from tests.ayudantes import modulo
from zarpa.api._async.communities import GlobalCommunitiesModule
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.users import GlobalUsersModule
from zarpa.objects.resp import Blog, Comment, Wiki, WalletHistoryItem


class PruebasComoDiccionario(unittest.TestCase):
    def test_lectura(self):
        blog = Blog({"blogId": "b1", "title": "Hola"})
        self.assertEqual((blog.title, blog["title"], blog.get("title"), blog.get("nada", 0)), ("Hola", "Hola", "Hola", 0))
        self.assertIn("blogId", blog)
        self.assertEqual((sorted(blog), sorted(blog.keys()), len(blog)), (["blogId", "title"], ["blogId", "title"], 2))
        self.assertEqual(sorted(blog.values()), ["Hola", "b1"])
        self.assertEqual(dict(blog.items()), {"blogId": "b1", "title": "Hola"})
        self.assertEqual(blog, {"blogId": "b1", "title": "Hola"})
        self.assertNotEqual(blog, Blog({"blogId": "b1", "title": "Hola"}))  #entre objetos, solo si es el mismo
        self.assertEqual(len({blog, blog}), 1)  #se pueden guardar en conjuntos
        self.assertIsInstance(blog, Mapping)
        self.assertEqual(dict(blog), {"blogId": "b1", "title": "Hola"})
        self.assertIn("Blog(", repr(blog))
        self.assertFalse(Blog({}))
        with self.assertRaises(KeyError):
            blog["nada"]


class PruebasConTipo(unittest.IsolatedAsyncioTestCase):
    async def test_wikis(self):
        blogs = modulo(CommunityBlogsModule, {"itemList": [{"itemId": "w1", "label": "T"}], "item": {"itemId": "w2"}})
        wikis = await blogs.get_wikis()
        self.assertIsInstance(wikis[0], Wiki)
        self.assertEqual((wikis[0].wikiId, wikis[0]["label"]), ("w1", "T"))
        self.assertEqual((await blogs.get_user_wikis("u1"))[0].title, "T")
        self.assertEqual((await blogs.get_catalog_wikis("c1"))[0].wikiId, "w1")
        self.assertEqual((await blogs.get_wiki_info("w2")).wikiId, "w2")

    async def test_blogs_globales_y_monedas(self):
        g = modulo(GlobalCommunitiesModule, {"blogList": [{"blogId": "b1"}], "blog": {"blogId": "b2"}, "commentList": [{"commentId": "c1"}]})
        self.assertIsInstance((await g.get_trending_blogs())[0], Blog)
        self.assertEqual((await g.get_announcements())[0].blogId, "b1")
        self.assertEqual((await g.get_global_blogs())[0].blogId, "b1")
        self.assertEqual((await g.get_global_blog("b2")).blogId, "b2")
        comentario = (await g.get_global_blog_comments("b2"))[0]
        self.assertIsInstance(comentario, Comment)
        self.assertEqual(comentario.commentId, "c1")
        u = modulo(GlobalUsersModule, {"coinHistoryList": [{"uid": "t1", "changedCoins": 3}]})
        movimiento = (await u.get_coin_history())[0]
        self.assertIsInstance(movimiento, WalletHistoryItem)
        self.assertEqual((movimiento.changedCoins, movimiento["uid"]), (3, "t1"))


if __name__ == "__main__":
    unittest.main()
