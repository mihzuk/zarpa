"""Las peticiones de blogs: qué ruta y qué datos manda cada función."""

import unittest

from tests.ayudantes import modulo
from zarpabot.api._async.sub.blogs import CommunityBlogsModule


class PruebasBlogs(unittest.IsolatedAsyncioTestCase):
    async def test_leer_un_blog_por_su_id(self):
        blogs = modulo(CommunityBlogsModule, {"blog": {"blogId": "blog-1", "content": "Presentación"}})
        blog = await blogs.get_blog_info("blog-1")
        self.assertEqual(blogs.req.llamadas, [("GET", "/x123/s/blog/blog-1", None)])
        self.assertEqual(blog.blogId, "blog-1")
        self.assertEqual(blog.content, "Presentación")

    async def test_publicar_editar_y_borrar(self):
        blogs = modulo(CommunityBlogsModule)
        await blogs.post_blog("Título", "[C]Texto")
        await blogs.edit_blog("blog-1", "Otro título", "Otro texto")
        await blogs.delete_blog("blog-1")
        (m1, r1, d1), (m2, r2, d2), (m3, r3, _) = blogs.req.llamadas
        self.assertEqual((m1, r1), ("POST", "/x123/s/blog"))
        self.assertEqual((d1["title"], d1["content"], d1["type"]), ("Título", "[C]Texto", 0))
        self.assertEqual((m2, r2, d2["title"], d2["content"]), ("POST", "/x123/s/blog/blog-1", "Otro título", "Otro texto"))
        self.assertEqual((m3, r3), ("DELETE", "/x123/s/blog/blog-1"))

    async def test_listas_de_blogs(self):
        blogs = modulo(CommunityBlogsModule, {"blogList": [{"blogId": "a"}, {"blogId": "b"}],
                                              "featuredList": [{"refObject": {"blogId": "c"}}]})
        recientes = await blogs.get_recent_blogs(2)
        self.assertEqual([b.blogId for b in recientes], ["a", "b"])
        self.assertIn("size=2", blogs.req.llamadas[0][1])


if __name__ == "__main__":
    unittest.main()
