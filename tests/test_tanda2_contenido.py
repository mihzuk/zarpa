"""Tanda 2 del plan (#37): contenido. Todo probado en vivo y borrado al terminar; aquí, qué ruta
y qué datos manda cada función y cómo lee la respuesta."""

import unittest

from tests.ayudantes import modulo
from zarpa.api._async.communities import GlobalCommunitiesModule
from zarpa.api._async.sub.adm import CommunityAdminModule
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.sub.community import CommunityModule
from zarpa.api._async.sub.users import CommunityUsersModule
from zarpa.api._async.users import GlobalUsersModule


def llamadas(m):
    return [(metodo, ruta) for metodo, ruta, _ in m.req.llamadas]


def datos(m, i=0):
    return m.req.llamadas[i][2]


class PruebasComentarios(unittest.IsolatedAsyncioTestCase):
    async def test_editar_y_likes_en_blogs(self):
        blogs = modulo(CommunityBlogsModule, {"comment": {"commentId": "c1", "content": "nuevo"}, "userProfileList": [{"uid": "u1"}]})
        self.assertEqual((await blogs.edit_blog_comment("b1", "c1", "nuevo")).content, "nuevo")
        self.assertEqual([u.userId for u in await blogs.get_comment_likes("b1", "c1")], ["u1"])
        self.assertEqual(llamadas(blogs), [
            ("POST", "/x123/s/blog/b1/comment/c1"),
            ("GET", "/x123/s/blog/b1/comment/c1/vote?start=0&size=25"),
        ])
        self.assertEqual(datos(blogs)["content"], "nuevo")

    async def test_comentarios_de_wiki(self):
        blogs = modulo(CommunityBlogsModule, {"comment": {"commentId": "c2"}, "commentList": [{"commentId": "c3"}], "userProfileList": []})
        await blogs.comment_on_wiki("w1", "re", replyTo="c1")
        self.assertEqual(datos(blogs)["respondTo"], "c1")
        self.assertEqual([c.commentId for c in await blogs.get_wiki_comment_replies("w1", "c1")], ["c3"])
        await blogs.edit_wiki_comment("w1", "c1", "x")
        await blogs.like_wiki_comment("w1", "c1")
        await blogs.unlike_wiki_comment("w1", "c1")
        self.assertEqual(await blogs.get_wiki_comment_likes("w1", "c1"), [])
        self.assertEqual(llamadas(blogs)[1:], [
            ("GET", "/x123/s/item/w1/comment/c1?start=0&size=25"),
            ("POST", "/x123/s/item/w1/comment/c1"),
            ("POST", "/x123/s/item/w1/comment/c1/vote"),
            ("DELETE", "/x123/s/item/w1/comment/c1/vote"),
            ("GET", "/x123/s/item/w1/comment/c1/vote?start=0&size=25"),
        ])
        self.assertEqual(datos(blogs, 3)["value"], 1)

    async def test_comentarios_del_muro(self):
        usuarios = modulo(CommunityUsersModule, {"comment": {"content": "y"}, "commentList": [{"commentId": "r1"}], "userProfileList": [{"uid": "u1"}]})
        self.assertEqual([c.commentId for c in await usuarios.get_wall_comment_replies("u", "c")], ["r1"])
        self.assertEqual((await usuarios.edit_wall_comment("u", "c", "y")).content, "y")
        await usuarios.like_wall_comment("u", "c")
        await usuarios.unlike_wall_comment("u", "c")
        self.assertEqual(len(await usuarios.get_wall_comment_likes("u", "c")), 1)
        self.assertEqual(llamadas(usuarios), [
            ("GET", "/x123/s/user-profile/u/comment/c?start=0&size=25"),
            ("POST", "/x123/s/user-profile/u/comment/c"),
            ("POST", "/x123/s/user-profile/u/comment/c/vote"),
            ("DELETE", "/x123/s/user-profile/u/comment/c/vote"),
            ("GET", "/x123/s/user-profile/u/comment/c/vote?start=0&size=25"),
        ])


class PruebasEncuestasYQuizzes(unittest.IsolatedAsyncioTestCase):
    async def test_encuestas(self):
        blogs = modulo(CommunityBlogsModule, {"blog": {"blogId": "p1"}, "polloptList": [{"title": "Sí"}]})
        self.assertEqual((await blogs.add_poll_option("p1", "Quizá")).blogId, "p1")
        self.assertEqual(await blogs.get_my_poll_votes("p1"), [{"title": "Sí"}])
        self.assertEqual(llamadas(blogs), [("POST", "/x123/s/blog/p1/poll/option"), ("GET", "/x123/s/blog/p1/poll/options-joined")])
        self.assertEqual(datos(blogs)["title"], "Quizá")

    async def test_crear_quiz(self):
        blogs = modulo(CommunityBlogsModule, {"blog": {"blogId": "q1"}})
        await blogs.create_quiz("Quiz", [
            {"title": "¿2+2?", "options": ["3", "4"], "correct": 1, "explanation": "Suma"},
            {"title": "¿Pares?", "options": ["2", "3", "4"], "correct": [0, 2]},
        ])
        enviado = datos(blogs)
        self.assertEqual(enviado["type"], 6)
        primera, segunda = enviado["quizQuestionList"]
        self.assertEqual(primera["extensions"]["quizAnswerExplanation"], "Suma")
        self.assertEqual([o["isCorrect"] for o in primera["extensions"]["quizQuestionOptList"]], [False, True])
        self.assertEqual([o["isCorrect"] for o in segunda["extensions"]["quizQuestionOptList"]], [True, False, True])

    async def test_responder_y_rankings(self):
        blogs = modulo(CommunityBlogsModule, {"quizResult": {"latestScore": 100}, "quizResultRankingList": [{"highestScore": 100}], "blogList": [{"blogId": "q1"}]})
        self.assertEqual((await blogs.answer_quiz("q1", {"p1": "o1", "p2": ["o2", "o3"]}, hell=True))["latestScore"], 100)
        self.assertEqual(datos(blogs), {"mode": 1, "quizAnswerList": [
            {"quizQuestionId": "p1", "optIdList": ["o1"]},
            {"quizQuestionId": "p2", "optIdList": ["o2", "o3"]},
        ], "timestamp": datos(blogs)["timestamp"]})
        self.assertEqual(len(await blogs.get_quiz_ranking("q1")), 1)
        self.assertEqual([b.blogId for b in await blogs.get_best_quizzes()], ["q1"])
        self.assertEqual(len(await blogs.get_trending_quizzes()), 1)
        self.assertEqual([r for _, r in llamadas(blogs)[1:]], [
            "/x123/s/blog/q1/quiz/result?start=0&size=25",
            "/x123/s/feed/quiz-best-quizzes?start=0&size=25",
            "/x123/s/feed/quiz-trending?start=0&size=25",
        ])


class PruebasMarcadoresYReacciones(unittest.IsolatedAsyncioTestCase):
    async def test_marcadores(self):
        blogs = modulo(CommunityBlogsModule, {"bookmarkList": [{"refObjectId": "b1"}]})
        await blogs.add_bookmark("w1", wiki=True)
        await blogs.remove_bookmark("w1")
        self.assertEqual(await blogs.get_bookmarks(), [{"refObjectId": "b1"}])
        self.assertEqual(datos(blogs), {"objectId": "w1", "objectType": 2, "timestamp": datos(blogs)["timestamp"]})
        self.assertEqual(llamadas(blogs)[1:], [("DELETE", "/x123/s/bookmark/w1"), ("GET", "/x123/s/bookmark?start=0&size=20")])

    async def test_reacciones_a_blogs(self):
        blogs = modulo(CommunityBlogsModule, {"reactionList": [{"key": "emoji:x"}]})
        await blogs.get_blog_reactions("b1")
        await blogs.add_blog_reaction("b1", "x")
        await blogs.add_blog_reaction("b1", "s1", kind="sticker", replace=True)
        await blogs.remove_blog_reaction("b1", "x")
        ruta = "/x123/s/blog/b1/reaction"
        self.assertEqual(llamadas(blogs), [("GET", ruta), ("POST", ruta), ("PUT", ruta), ("DELETE", ruta + "/emoji%3Ax")])

    async def test_categorias_de_un_blog(self):
        blogs = modulo(CommunityBlogsModule, {"taggedBlogCategoryIdList": ["k1"]})
        self.assertEqual(await blogs.set_blog_categories("b1", ["k1", "k2"]), ["k1"])
        self.assertEqual(llamadas(blogs), [("POST", "/x123/s/blog/b1/blog-category")])


class PruebasWikis(unittest.IsolatedAsyncioTestCase):
    async def test_crear_y_editar(self):
        blogs = modulo(CommunityBlogsModule, {"item": {"itemId": "w1"}})
        self.assertEqual((await blogs.create_wiki("T", "C", images=["http://i"], props={"Tipo": "Bloque"}))["itemId"], "w1")
        await blogs.edit_wiki("w1", content="nuevo")
        enviado = datos(blogs)
        self.assertEqual(enviado["label"], "T")
        self.assertEqual(enviado["mediaList"], [[100, "http://i", None]])
        self.assertEqual(enviado["extensions"]["props"], [{"title": "Tipo", "type": "text", "value": "Bloque"}])
        self.assertNotIn("label", datos(blogs, 1))
        self.assertEqual(llamadas(blogs), [("POST", "/x123/s/item"), ("POST", "/x123/s/item/w1")])

    async def test_colaboradores_guardar_y_copiar(self):
        blogs = modulo(CommunityBlogsModule, {"contributorList": [{"uid": "u1"}], "item": {"itemId": "w2"}})
        self.assertEqual([u.userId for u in await blogs.get_wiki_contributors("w1")], ["u1"])
        await blogs.set_wiki_contributors("w1", ["u2"])
        await blogs.save_wiki("w1")
        await blogs.unsave_wiki("w1")
        self.assertEqual((await blogs.fork_wiki("w1"))["itemId"], "w2")
        await blogs.remove_from_catalog(["w1", "w3"])
        self.assertEqual([r for _, r in llamadas(blogs)], [
            "/x123/s/item/w1/contributors",
            "/x123/s/item/w1/contributors",
            "/x123/s/item/w1/tag",
            "/x123/s/item/w1/batch-delete",
            "/x123/s/item/w1/fork",
            "/x123/s/item/w1/batch-delete",
        ])
        self.assertEqual(datos(blogs, 1)["contributorUidList"], ["u2"])
        self.assertEqual(datos(blogs, 2)["destinationUid"], "yo")
        self.assertEqual(datos(blogs, 3)["sourceUid"], "yo")
        self.assertNotIn("sourceUid", datos(blogs, 5))
        self.assertEqual(datos(blogs, 5)["itemIdList"], ["w1", "w3"])

    async def test_catalogo(self):
        blogs = modulo(CommunityBlogsModule, {"itemCategory": {"label": "A"}, "itemCategoryList": [], "itemList": [{"itemId": "w1"}], "itemPreviews": {"k1": []}, "api:statuscode": 0})
        self.assertEqual(await blogs.get_catalog_category("k1"), {"itemCategory": {"label": "A"}, "itemCategoryList": [], "itemList": [{"itemId": "w1"}]})
        self.assertEqual(len(await blogs.get_catalog_wikis("k1")), 1)
        self.assertEqual(await blogs.get_catalog_previews(["k1", "k2"]), {"k1": []})
        self.assertEqual([r for _, r in llamadas(blogs)], [
            "/x123/s/item-category/k1?start=0&size=25",
            "/x123/s/item-category/k1/list?start=0&size=25",
            "/x123/s/item-category/k1,k2/item-previews",
        ])


class PruebasStaff(unittest.IsolatedAsyncioTestCase):
    async def test_categorias_de_blogs(self):
        adm = modulo(CommunityAdminModule, {"blogCategory": {"categoryId": "k1"}})
        self.assertEqual((await adm.create_blog_category("A"))["categoryId"], "k1")
        await adm.edit_blog_category("k1", title="B", hidden=True)
        await adm.edit_blog_category("k1", hidden=False)
        await adm.reorder_blog_categories(["k2", "k1"])
        await adm.delete_blog_category("k1")
        self.assertEqual(llamadas(adm), [
            ("POST", "/x123/s/blog-category"),
            ("POST", "/x123/s/blog-category/k1"),
            ("POST", "/x123/s/blog-category/k1"),
            ("POST", "/x123/s/blog-category/position"),
            ("DELETE", "/x123/s/blog-category/k1"),
        ])
        self.assertEqual((datos(adm, 1)["label"], datos(adm, 1)["status"]), ("B", 9))
        self.assertEqual(datos(adm, 2)["status"], 0)
        self.assertNotIn("label", datos(adm, 2))
        self.assertEqual(datos(adm, 3)["blogCategoryIdList"], ["k2", "k1"])

    async def test_catalogo_y_solicitudes(self):
        adm = modulo(CommunityAdminModule, {"knowledgeBaseRequest": {"requestId": "r1"}})
        await adm.edit_wiki_category("k1", title="B")
        await adm.delete_wiki_category("k1")
        self.assertEqual((await adm.get_wiki_submission("r1"))["requestId"], "r1")
        self.assertEqual(llamadas(adm), [
            ("POST", "/x123/s/item-category/k1"),
            ("DELETE", "/x123/s/item-category/k1"),
            ("GET", "/x123/s/knowledge-base-request/r1"),
        ])


class PruebasEnlacesYGlobal(unittest.IsolatedAsyncioTestCase):
    async def test_enlace_para_compartir(self):
        enlace = {"linkInfoV2": {"extensions": {"linkInfo": {"shareURLShortCode": "https://altamino.top/p/abc"}}}}
        comunidad = modulo(CommunityModule, enlace)
        self.assertEqual(await comunidad.get_share_link("b1"), "https://altamino.top/p/abc")
        self.assertEqual(llamadas(comunidad), [("POST", "/x123/s/link-resolution")])
        self.assertEqual(datos(comunidad)["objectType"], 1)
        self.assertEqual(await modulo(CommunityModule, {}).get_share_link("b1"), "")

    async def test_blogs_globales(self):
        g = modulo(GlobalCommunitiesModule, {"blog": {"title": "T"}, "userProfileList": [{"uid": "u"}], "commentList": [], "comment": {"commentId": "c1"}})
        self.assertEqual((await g.get_global_blog("b1"))["title"], "T")
        await g.like_global_blog("b1")
        await g.unlike_global_blog("b1")
        self.assertEqual(len(await g.get_global_blog_likes("b1")), 1)
        self.assertEqual(await g.get_global_blog_comments("b1"), [])
        await g.comment_on_global_blog("b1", "hola", replyTo="c0")
        await g.delete_global_blog_comment("b1", "c1")
        await g.tip_global_blog("b1", 2)
        self.assertEqual(llamadas(g), [
            ("GET", "/g/s/blog/b1"),
            ("POST", "/g/s/blog/b1/g-vote"),
            ("DELETE", "/g/s/blog/b1/g-vote"),
            ("GET", "/g/s/blog/b1/g-vote?start=0&size=25"),
            ("GET", "/g/s/blog/b1/g-comment?sort=newest&start=0&size=25"),
            ("POST", "/g/s/blog/b1/g-comment"),
            ("DELETE", "/g/s/blog/b1/g-comment/c1"),
            ("POST", "/g/s/blog/b1/tipping"),
        ])
        self.assertEqual(datos(g, 1)["value"], 4)
        self.assertEqual(datos(g, 5)["respondTo"], "c0")
        self.assertEqual(datos(g, 7)["coins"], 2)

    async def test_identificar_comunidad(self):
        g = modulo(GlobalCommunitiesModule, {"community": {"ndcId": 302}, "isCurrentUserJoined": True, "path": "x302/community/302", "api:statuscode": 0})
        self.assertEqual((await g.identify_community("https://altamino.top/c/MinecraftES"))["community"]["ndcId"], 302)
        self.assertEqual(llamadas(g)[0][1], "/g/s/community/link-identify?q=https%3A%2F%2Faltamino.top%2Fc%2FMinecraftES")

    async def test_identificar_invitacion(self):
        respuesta = {"community": {"ndcId": 245}, "isCurrentUserJoined": False, "invitationId": "inv1",
                     "invitation": {"inviteCode": "abc"}, "isMembershipRequestedByCurrentUser": False,
                     "path": "x245/community/245", "api:statuscode": 0}
        g = modulo(GlobalCommunitiesModule, respuesta)
        info = await g.identify_community("https://altamino.top/invite/abc")
        self.assertEqual((info["invitationId"], info["invitation"]["inviteCode"]), ("inv1", "abc"))
        self.assertFalse(info["isMembershipRequestedByCurrentUser"])
        self.assertNotIn("api:statuscode", info)

    async def test_muro_global(self):
        u = modulo(GlobalUsersModule, {"commentList": [{"commentId": "c1"}], "comment": {"commentId": "c2"}})
        self.assertEqual([c.commentId for c in await u.get_global_wall_comments("u1")], ["c1"])
        self.assertEqual((await u.comment_on_global_wall("u1", "hola", replyTo="c1")).commentId, "c2")
        await u.delete_global_wall_comment("u1", "c2")
        self.assertEqual(llamadas(u), [
            ("GET", "/g/s/user-profile/u1/g-comment?sort=newest&start=0&size=25"),
            ("POST", "/g/s/user-profile/u1/g-comment"),
            ("DELETE", "/g/s/user-profile/u1/g-comment/c2"),
        ])
        self.assertEqual(datos(u, 1)["respondTo"], "c1")
