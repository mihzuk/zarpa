"""Lecturas encontradas con el sondeo bruto de rutas (#30), probadas en vivo."""

import unittest

from tests.ayudantes import modulo
from zarpa.api._async.communities import GlobalCommunitiesModule
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.sub.chats import CommunityChatsModule
from zarpa.api._async.sub.community import CommunityModule
from zarpa.api._async.sub.users import CommunityUsersModule
from zarpa.api._async.users import GlobalUsersModule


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


class PruebasResto(unittest.IsolatedAsyncioTestCase):
    async def test_usuarios_globales(self):
        g = modulo(GlobalUsersModule, {"blockedUidList": ["a"], "userProfileList": [{"uid": "u1"}], "visitors": [{"visitTime": "t"}],
                                       "basicProfile": {"age": 1}, "pushSettings": [{}], "affiliations": [302]})
        self.assertEqual(await g.get_block_list(), {"blockedUidList": ["a"], "blockerUidList": []})
        await g.get_global_blocked_users()
        await g.get_global_followers("u1")
        await g.get_global_following("u1")
        self.assertEqual(await g.get_global_visitors(), [{"visitTime": "t"}])
        await g.get_global_online_users()
        self.assertEqual(await g.get_account_basic_info(), {"age": 1})
        self.assertEqual(await g.get_push_settings(), [{}])
        self.assertEqual(await g.get_affiliations(), [302])
        self.assertEqual([r.split("?")[0] for r in rutas(g)], [
            "/g/s/block/full-list", "/g/s/block", "/g/s/user-profile/u1/member", "/g/s/user-profile/u1/joined",
            "/g/s/user-profile/yo/visitors", "/g/s/live-layer", "/g/s/persona/profile/basic",
            "/g/s/account/push-settings", "/g/s/account/affiliations"])

    async def test_globales_de_comunidades(self):
        g = modulo(GlobalCommunitiesModule, {"notificationList": [{"n": 1}], "paging": {"nextPageToken": "t"}, "liveLayerList": [],
                                             "blogList": [], "community": {"ndcId": 0}, "configuration": {"general": {}},
                                             "api:statuscode": 0, "premiumFeatureEnabled": True, "storeSectionList": [],
                                             "stickerCollectionList": [], "chatBubbleList": [], "avatarFrameList": [], "templateList": []})
        pagina = await g.get_global_notifications_page(size=1)
        self.assertEqual((len(pagina), pagina.next_page_token), (1, "t"))
        await g.get_live_layers()
        await g.get_global_blogs()
        self.assertEqual((await g.get_global_community_info())["ndcId"], 0)
        await g.get_global_configuration()
        self.assertTrue((await g.get_membership())["premiumFeatureEnabled"])
        for f in (g.get_store_sections, g.get_store_stickers, g.get_global_chat_bubbles, g.get_global_avatar_frames,
                  g.get_global_sticker_collections, g.get_global_chat_bubble_templates):
            self.assertEqual(await f(), [])
        self.assertTrue(all(r.startswith("/g/s/") for r in rutas(g)))

    async def test_comunidad(self):
        c = modulo(CommunityModule, {"blockerUidList": ["b"], "liveLayerList": [{"topic": "x"}], "folderList": [], "stats": {"filesCount": 0},
                                     "templateList": [], "chatBubble": {"bubbleId": "b1"}, "avatarFrame": {"frameId": "f1"},
                                     "stickerCollectionList": [], "storeItemList": [], "storeSectionList": [], "noticeList": []})
        self.assertEqual((await c.get_block_list())["blockerUidList"], ["b"])
        self.assertEqual(await c.get_live_layers(), [{"topic": "x"}])
        await c.get_shared_folders()
        self.assertEqual(await c.get_shared_folder_stats(), {"filesCount": 0})
        await c.get_chat_bubble_templates()
        self.assertEqual((await c.get_chat_bubble("b1"))["bubbleId"], "b1")
        self.assertEqual((await c.get_avatar_frame("f1"))["frameId"], "f1")
        await c.get_community_stickers()
        await c.get_community_store_items("chat-bubble")
        await c.get_community_store_sections()
        await c.get_notices(type="management")
        r = rutas(c)
        self.assertTrue(all(x.startswith("/x123/s/") for x in r))
        self.assertIn("type=management", r[-1])

    async def test_blogs(self):
        b = modulo(CommunityBlogsModule, {"blogList": [{"blogId": "b1"}], "itemCategoryList": [{"categoryId": "k"}]})
        self.assertEqual([x.blogId for x in await b.get_more_featured_blogs()], ["b1"])
        self.assertEqual(await b.get_wiki_categories(), [{"categoryId": "k"}])


if __name__ == "__main__":
    unittest.main()
