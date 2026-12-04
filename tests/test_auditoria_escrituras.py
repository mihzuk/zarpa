"""Escrituras de la auditoría (#30), probadas en vivo y deshechas al terminar: comentarios,
likes, encuestas, propinas, perfil, enlaces y coanfitriones. Aquí, qué ruta y qué datos manda cada una."""

import unittest

from tests.ayudantes import modulo
from zarpa.api._async.communities import GlobalCommunitiesModule
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.sub.chats import CommunityChatsModule
from zarpa.api._async.sub.users import CommunityUsersModule


def llamadas(m):
    return [(metodo, ruta) for metodo, ruta, _ in m.req.llamadas]


class PruebasComentarios(unittest.IsolatedAsyncioTestCase):
    async def test_comentar_responder_y_borrar(self):
        blogs = modulo(CommunityBlogsModule, {"comment": {"commentId": "c1", "content": "hola"}})
        comentario = await blogs.comment_on_blog("b1", "hola")
        self.assertEqual(comentario.content, "hola")
        await blogs.comment_on_blog("b1", "re", replyTo="c1")
        await blogs.delete_blog_comment("b1", "c1")
        self.assertNotIn("respondTo", blogs.req.llamadas[0][2])
        self.assertEqual(blogs.req.llamadas[1][2]["respondTo"], "c1")
        self.assertEqual(llamadas(blogs)[2], ("DELETE", "/x123/s/blog/b1/comment/c1"))

    async def test_likes_de_comentarios_y_wikis(self):
        blogs = modulo(CommunityBlogsModule, {})
        await blogs.like_comment("b1", "c1")
        await blogs.unlike_comment("b1", "c1")
        await blogs.like_wiki("w1")
        await blogs.unlike_wiki("w1")
        self.assertEqual([m for m, _ in llamadas(blogs)], ["POST", "DELETE", "POST", "DELETE"])
        self.assertTrue(llamadas(blogs)[0][1].startswith("/x123/s/blog/b1/comment/c1/vote"))
        self.assertTrue(llamadas(blogs)[2][1].startswith("/x123/s/item/w1/vote"))
        self.assertEqual(blogs.req.llamadas[2][2]["value"], 4)

    async def test_comentarios_de_wiki_y_muro(self):
        blogs = modulo(CommunityBlogsModule, {"comment": {"commentId": "c1"}})
        await blogs.comment_on_wiki("w1", "hola")
        await blogs.delete_wiki_comment("w1", "c1")
        self.assertEqual(llamadas(blogs), [("POST", "/x123/s/item/w1/comment"), ("DELETE", "/x123/s/item/w1/comment/c1")])
        usuarios = modulo(CommunityUsersModule, {"comment": {"commentId": "c1", "content": "hola"}})
        #devuelve el comentario, como el del muro global: su commentId sirve para borrarlo
        comentario = await usuarios.comment_on_wall("u1", "hola")
        self.assertEqual((comentario.commentId, comentario.content), ("c1", "hola"))
        await usuarios.delete_wall_comment("u1", comentario.commentId)
        self.assertEqual(llamadas(usuarios), [("POST", "/x123/s/user-profile/u1/comment"),
                                              ("DELETE", "/x123/s/user-profile/u1/comment/c1")])


class PruebasEncuestasYPropinas(unittest.IsolatedAsyncioTestCase):
    async def test_encuesta(self):
        blogs = modulo(CommunityBlogsModule, {"blog": {"blogId": "p1"}})
        encuesta = await blogs.create_poll("¿Sí o no?", ["Sí", "No"])
        self.assertEqual(encuesta.blogId, "p1")
        datos = blogs.req.llamadas[0][2]
        self.assertEqual((datos["type"], [o["title"] for o in datos["polloptList"]]), (4, ["Sí", "No"]))
        await blogs.vote_poll("p1", "o1")
        self.assertEqual(llamadas(blogs)[1], ("POST", "/x123/s/blog/p1/poll/option/o1/vote"))

    async def test_propinas(self):
        blogs = modulo(CommunityBlogsModule, {"tippedUserList": [{"uid": "u1"}]})
        await blogs.tip_blog("b1", 5)
        datos = blogs.req.llamadas[0][2]
        self.assertEqual(datos["coins"], 5)
        self.assertTrue(datos["tippingContext"]["transactionId"])
        self.assertEqual(await blogs.get_blog_tippers("b1"), [{"uid": "u1"}])
        chats = modulo(CommunityChatsModule, {"api:statuscode": 0, "tipSummary": {"totalCoins": 3}})
        self.assertEqual(await chats.get_chat_tips("c1"), {"tipSummary": {"totalCoins": 3}})


class PruebasPerfilEnlacesYCoanfitriones(unittest.IsolatedAsyncioTestCase):
    async def test_perfil_solo_manda_lo_que_cambia(self):
        usuarios = modulo(CommunityUsersModule, {"userProfile": {"uid": "yo", "nickname": "Nuevo"}})
        perfil = await usuarios.edit_profile(nickname="Nuevo")
        self.assertEqual(perfil.nickname, "Nuevo")
        self.assertEqual(sorted(usuarios.req.llamadas[0][2]), ["nickname", "timestamp"])
        self.assertEqual(llamadas(usuarios)[0], ("POST", "/x123/s/user-profile/yo"))

    async def test_resolver_enlace(self):
        globales = modulo(GlobalCommunitiesModule, {"linkInfoV2": {"path": "x302/blog/b1"}})
        self.assertEqual((await globales.resolve_link("https://altamino.top/p/abc"))["path"], "x302/blog/b1")
        self.assertEqual(llamadas(globales)[0][1], "/g/s/link-resolution?q=https%3A%2F%2Faltamino.top%2Fp%2Fabc")

    async def test_quitar_coanfitrion_usa_la_ruta_con_s(self):
        chats = modulo(CommunityChatsModule, {})
        await chats.delete_co_host("c1", "u1")
        self.assertEqual(llamadas(chats), [("DELETE", "/x123/s/chat/thread/c1/co-host/u1")])


if __name__ == "__main__":
    unittest.main()
