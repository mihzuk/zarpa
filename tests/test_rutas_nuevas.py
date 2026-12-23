"""Las rutas nuevas del servidor de AltAmino: qué ruta y qué datos manda cada función, en asíncrono y en síncrono."""

import unittest

from tests.ayudantes import ambos, hacer
from zarpa.api._async.chats import GlobalChatsModule
from zarpa.api._async.communities import GlobalCommunitiesModule
from zarpa.api._async.sub.adm import CommunityAdminModule
from zarpa.api._async.sub.altacm import AltACMModule
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.sub.chats import CommunityChatsModule
from zarpa.api._async.sub.community import CommunityModule
from zarpa.api._async.users import GlobalUsersModule
from zarpa.utils import exceptions

#(clase, llamada, método, ruta, datos esperados o None)
CASOS = [
    #cuenta
    (GlobalUsersModule, lambda m: m.get_recent_visitors(), "GET", "/g/s/account/recent-visitors", None),
    (GlobalUsersModule, lambda m: m.get_birthday(), "GET", "/g/s/persona/profile/birthday", None),
    (GlobalUsersModule, lambda m: m.set_birthday(2000, 5, 9), "POST", "/g/s/persona/profile/birthday", {"year": 2000, "month": 5, "day": 9}),
    (GlobalUsersModule, lambda m: m.follow_users(["u1", "u2"]), "POST", "/g/s/persona/onboarding-following", {"followingUserIds": ["u1", "u2"]}),
    (GlobalUsersModule, lambda m: m.link_community(302), "POST", "/g/s/user-profile/yo/linked-community/302", None),
    (GlobalUsersModule, lambda m: m.unlink_community(302), "DELETE", "/g/s/user-profile/yo/linked-community/302", None),
    (GlobalUsersModule, lambda m: m.reorder_linked_communities([2, 1]), "POST", "/g/s/user-profile/yo/linked-community/reorder", {"ndcIds": [2, 1]}),
    (GlobalUsersModule, lambda m: m.get_card_color_options(), "GET", "/g/s/user-profile/me/card-color/options", None),
    (GlobalUsersModule, lambda m: m.get_marriage(), "GET", "/g/s/marriage/user/yo", None),
    (GlobalUsersModule, lambda m: m.get_marriage("u1"), "GET", "/g/s/marriage/user/u1", None),
    (GlobalUsersModule, lambda m: m.get_marriage_proposals(), "GET", "/g/s/marriage/proposals", None),
    (GlobalUsersModule, lambda m: m.propose_marriage("u1", "¿sí?"), "POST", "/g/s/marriage/proposal", {"uid": "u1", "message": "¿sí?"}),
    (GlobalUsersModule, lambda m: m.propose_marriage("u1"), "POST", "/g/s/marriage/proposal", {"uid": "u1"}),
    (GlobalUsersModule, lambda m: m.answer_marriage_proposal("p1", "decline"), "POST", "/g/s/marriage/proposal/p1/decline", None),
    (GlobalUsersModule, lambda m: m.divorce(), "POST", "/g/s/marriage/divorce", None),
    (GlobalUsersModule, lambda m: m.search_music("gato azul"), "GET", "/g/s/music/search?q=gato%20azul", None),
    (GlobalUsersModule, lambda m: m.get_youtube_music("v1"), "GET", "/g/s/music/youtube/v1", None),
    (GlobalUsersModule, lambda m: m.get_youtube_video("v1"), "GET", "/g/s/media/youtube/v1", None),
    (GlobalUsersModule, lambda m: m.set_music_clip(1000, 31000), "POST", "/g/s/user-profile/me/music/clip", {"startMs": 1000, "endMs": 31000}),
    (GlobalUsersModule, lambda m: m.set_music_clip(None), "POST", "/g/s/user-profile/me/music/clip", {"startMs": None, "endMs": None}),
    (GlobalUsersModule, lambda m: m.report_music("u1", "spam", "mal"), "POST", "/g/s/user-profile/u1/music/report", {"reason": "spam", "note": "mal"}),
    (GlobalUsersModule, lambda m: m.report_music("u1", "other"), "POST", "/g/s/user-profile/u1/music/report", {"reason": "other"}),
    (GlobalUsersModule, lambda m: m.get_plus_features(), "GET", "/g/s/plus-features", None),
    (GlobalUsersModule, lambda m: m.get_plus_access(), "GET", "/g/s/plus-features/me", None),
    (GlobalUsersModule, lambda m: m.get_wallet_products(), "GET", "/g/s/wallet/product", None),
    (GlobalUsersModule, lambda m: m.account_exists("a@b.c"), "POST", "/g/s/auth/account_exist_check", {"email": "a@b.c"}),
    #comunidades
    (GlobalCommunitiesModule, lambda m: m.get_popular_communities(), "GET", "/g/s/community/popular?start=0&size=25", None),
    (GlobalCommunitiesModule, lambda m: m.get_emerging_communities("es", 3, 5, 10), "GET", "/g/s/community/emerging?start=5&size=10&language=es&categoryId=3", None),
    (GlobalCommunitiesModule, lambda m: m.get_managed_communities(), "GET", "/g/s/community/managed?start=0&size=25", None),
    (GlobalCommunitiesModule, lambda m: m.get_managed_communities("gato azul"), "GET", "/g/s/community/managed?start=0&size=25&q=gato%20azul", None),
    (GlobalCommunitiesModule, lambda m: m.get_highlights(), "GET", "/g/s/highlights?start=0&size=20", None),
    (GlobalCommunitiesModule, lambda m: m.get_spotlight("m1", "es"), "GET", "/g/s/topic/0/feed/spotlight?moduleId=m1&start=0&size=15&language=es", None),
    (GlobalCommunitiesModule, lambda m: m.get_discover_chats("m1"), "GET", "/g/s/topic/0/feed/chat?moduleId=m1&start=0&size=20", None),
    (GlobalCommunitiesModule, lambda m: m.get_global_stories(), "GET", "/g/s/topic/0/feed/story?start=0&size=15", None),
    (GlobalCommunitiesModule, lambda m: m.vote_announcement("a1"), "POST", "/g/s/announcement/a1/vote", {"value": 4}),
    (GlobalCommunitiesModule, lambda m: m.unvote_announcement("a1"), "DELETE", "/g/s/announcement/a1/vote", None),
    (GlobalCommunitiesModule, lambda m: m.activate_chat_bubble("b1"), "POST", "/g/s/chat/chat-bubble/b1/activate", None),
    (GlobalCommunitiesModule, lambda m: m.deactivate_chat_bubble("b1"), "POST", "/g/s/chat/chat-bubble/b1/deactivate", None),
    (GlobalCommunitiesModule, lambda m: m.generate_chat_bubble("t1", b"zip"), "POST", "/g/s/chat/chat-bubble/templates/t1/generate", b"zip"),
    #blogs
    (CommunityBlogsModule, lambda m: m.get_next_quiz("q1"), "GET", "/x123/s/blog/q1/quiz/next", None),
    (CommunityBlogsModule, lambda m: m.get_blog_feed(), "GET", "/x123/s/feed/blog?start=0&size=25", None),
    (CommunityBlogsModule, lambda m: m.get_following_blogs(), "GET", "/x123/s/feed/blog-following?start=0&size=25", None),
    (CommunityBlogsModule, lambda m: m.vote_story_poll("s1", "o1"), "POST", "/x123/s/scene/s1/poll/option/o1/vote", None),
    (CommunityBlogsModule, lambda m: m.thank_blog_tipper("b1", "u1"), "POST", "/x123/s/blog/b1/tipping/tipped-users/u1/thank", None),
    (CommunityBlogsModule, lambda m: m.thank_wiki_tipper("w1", "u1"), "POST", "/x123/s/item/w1/tipping/tipped-users/u1/thank", None),
    (CommunityModule, lambda m: m.get_live_layer_detail("public-live-chats"), "GET", "/x123/s/live-layer/public-live-chats?start=0&size=20", None),
    (CommunityModule, lambda m: m.get_live_layer_detail("public-vv-chats", 10, 5, "tok 1", 99), "GET", "/x99/s/live-layer/public-vv-chats?start=10&size=5&pageToken=tok%201", None),
    #moderación
    (CommunityAdminModule, lambda m: m.approve_join_request("r1"), "POST", "/x123/s/community/membership-request/r1/approve", None),
    (CommunityAdminModule, lambda m: m.reject_join_request("r1"), "POST", "/x123/s/community/membership-request/r1/reject", None),
    (CommunityAdminModule, lambda m: m.get_message_templates(), "GET", "/x123/s/admin/message-template", None),
    (CommunityAdminModule, lambda m: m.cancel_role_invite("n1"), "DELETE", "/x123/s/notice/n1", None),
    (CommunityAdminModule, lambda m: m.reorder_store_stickers("s1", ["c2", "c1"]), "POST", "/x123/s/store/sections/s1/items/reorder", {"objectIdList": ["c2", "c1"]}),
    (CommunityAdminModule, lambda m: m.remove_store_stickers("s1", "c1"), "DELETE", "/x123/s/store/sections/s1/items/target-object/c1", None),
    #ACM
    (AltACMModule, lambda m: m.get_min_info(), "GET", "/g/s-x123/community/min-info", None),
    (AltACMModule, lambda m: m.get_main_topics(), "GET", "/g/s-x123/community/main-topics", None),
    (AltACMModule, lambda m: m.set_main_topics([1, 2]), "POST", "/g/s-x123/community/main-topics", {"mainTopics": [1, 2]}),
    (AltACMModule, lambda m: m.suggest_topics("gatos", "es"), "GET", "/x123/s/topic/suggest-topics?q=gatos&language=es", None),
    (AltACMModule, lambda m: m.edit_settings(name="Gatos", joinType=1), "POST", "/g/s-x123/community/settings", {"name": "Gatos", "joinType": 1}),
    (AltACMModule, lambda m: m.get_external_sources(), "GET", "/g/s-x123/external-source?start=0&size=25", None),
    (AltACMModule, lambda m: m.get_external_source("f1"), "GET", "/g/s-x123/external-source/f1", None),
    (AltACMModule, lambda m: m.add_external_source("r/gatos", 2), "POST", "/g/s-x123/external-source", {"type": 2, "url": "r/gatos"}),
    (AltACMModule, lambda m: m.remove_external_source("f1"), "DELETE", "/g/s-x123/external-source/f1", None),
    (AltACMModule, lambda m: m.remove_kindred_community(150), "DELETE", "/g/s-x123/community/kindred/150", None),
    (AltACMModule, lambda m: m.reorder_kindred_communities([150, 302]), "POST", "/g/s-x123/community/kindred/reorder", {"ndcIdList": [150, 302]}),
    (AltACMModule, lambda m: m.get_review_requests(), "GET", "/x123/s/community/review-request?start=0&size=25", None),
    (AltACMModule, lambda m: m.request_review(), "POST", "/x123/s/community/review-request", None),
    (AltACMModule, lambda m: m.get_listing_alert(), "GET", "/x123/s/community/official-listing-alert", None),
    (AltACMModule, lambda m: m.check_push(), "GET", "/x123/s/push/check", None),
    (AltACMModule, lambda m: m.get_push_tasks([1, 5]), "GET", "/x123/s/push?start=0&size=25&status=1,5", None),
    (AltACMModule, lambda m: m.get_push_task("t1"), "GET", "/x123/s/push/t1", None),
    (AltACMModule, lambda m: m.send_push("¡Evento!", "ndc://x123/blog/b1", 99), "POST", "/x123/s/push",
     {"payload": {"aps": {"alert": "¡Evento!"}, "u": "ndc://x123/blog/b1"}, "scheduledTime": 99}),
    (AltACMModule, lambda m: m.send_push("¡Evento!"), "POST", "/x123/s/push", {"payload": {"aps": {"alert": "¡Evento!"}}, "scheduledTime": 0}),
    (AltACMModule, lambda m: m.cancel_push("t1"), "POST", "/x123/s/push/t1/status", {"status": 5}),
]


def chats(clase, prefijo):
    return [
        (clase, lambda m: m.get_reaction_users("c1", "m1"), "GET", f"{prefijo}/chat/thread/c1/message/m1/reaction-users?start=0&size=30", None),
        (clase, lambda m: m.get_reaction_users("c1", "m1", "❤"), "GET", f"{prefijo}/chat/thread/c1/message/m1/reaction-users?start=0&size=30&key=%E2%9D%A4", None),
        (clase, lambda m: m.set_chat_tipping("c1"), "POST", f"{prefijo}/chat/thread/c1/tipping-perm-status/enable", None),
        (clase, lambda m: m.set_chat_tipping("c1", False), "POST", f"{prefijo}/chat/thread/c1/tipping-perm-status/disable", None),
        (clase, lambda m: m.claim_chat_host("c1"), "POST", f"{prefijo}/chat/thread/c1/transfer-organizer/apply", None),
        (clase, lambda m: m.ring_to_call("c1", "u1"), "POST", f"{prefijo}/chat/thread/c1/member/u1/invite-av-chat", None),
        (clase, lambda m: m.can_invite_to_chat("u1"), "GET", f"{prefijo}/user-profile/yo/chat-invite-check/u1", None),
        (clase, lambda m: m.get_view_once_state("v1"), "GET", f"{prefijo}/chat/view-once/v1", None),
        (clase, lambda m: m.get_chat_category("k1", "es"), "GET", f"{prefijo}/chat/thread/explore/categories/k1?language=es&start=0&size=20", None),
        (clase, lambda m: m.thank_chat_tipper("c1", "u1"), "POST", f"{prefijo}/chat/thread/c1/tipping/tipped-users/u1/thank", None),
        (clase, lambda m: m.roll_dice("c1", 20, "es"), "POST", f"{prefijo}/chat/thread/c1/message", {"content": "/d20", "altaminoDiceLanguage": "es"}),
        (clase, lambda m: m.flip_coin("c1", "en"), "POST", f"{prefijo}/chat/thread/c1/message", {"content": "/coin", "altaminoDiceLanguage": "en"}),
        (clase, lambda m: m.send_message("c1", "hola", mentionUserIds=["u1"], extensions={"custom": 1}, diceLanguage="es"), "POST", f"{prefijo}/chat/thread/c1/message", {"content": "hola", "altaminoDiceLanguage": "es", "extensions": {"custom": 1, "mentionedArray": [{"uid": "u1"}]}}),
        (clase, lambda m: m.send_message("c1", "hola", extensions={"altaminoPersona": {"personaId": "p1"}}), "POST", f"{prefijo}/chat/thread/c1/message", {"content": "hola", "extensions": {"altaminoPersona": {"personaId": "p1"}}}),
    ]


CASOS += chats(GlobalChatsModule, "/g/s") + chats(CommunityChatsModule, "/x123/s")


class PruebasRutasNuevas(unittest.TestCase):
    def test_ruta_y_datos(self):
        for clase, llamada, metodo, ruta, datos in CASOS:
            for m in ambos(clase, {"api:statuscode": 0}):
                with self.subTest(ruta=ruta, sincrono=hasattr(m.req, "make_request")):
                    hacer(llamada(m))
                    hecho_metodo, hecha_ruta, enviados = m.req.llamadas[-1]
                    self.assertEqual((hecho_metodo, hecha_ruta), (metodo, ruta))
                    if isinstance(datos, dict):
                        self.assertEqual({k: enviados.get(k) for k in datos}, datos)
                    elif datos is not None:
                        self.assertEqual(enviados, datos)

    def test_respuestas(self):
        respuesta = {
            "birthday": {"year": 2000}, "marriage": {"id": "m1"}, "incoming": [{"id": "p1"}],
            "proposal": {"id": "p2"}, "trackList": [{"id": "t"}], "youtube": {"status": "ready"},
            "features": {"card_color": True}, "productList": [{"sku": "s"}],
            "communityList": [{"ndcId": 1}], "chatBubble": {"bubbleId": "b1"}, "blog": {"blogId": "q2"},
            "blogList": [{"blogId": "b1"}], "communityMembershipRequest": {"requestId": "r1"},
            "messageTemplateList": [{"title": "t"}], "community": {"ndcId": 123},
            "topicList": [{"name": "gatos"}], "externalSourceList": [{"sourceId": "f1"}],
            "externalSource": {"sourceId": "f1"}, "communityReviewRequestList": [{"status": 1}],
            "officialListingAlert": {"content": "lista"}, "pushTask": {"pushTaskId": "t1"},
            "thread": {"threadId": "c1"},
        }
        for u in ambos(GlobalUsersModule, respuesta):
            self.assertEqual(hacer(u.get_birthday()), {"year": 2000})
            self.assertEqual(hacer(u.get_marriage()), {"id": "m1"})
            self.assertEqual(hacer(u.get_marriage_proposals()), {"incoming": [{"id": "p1"}], "outgoing": []})
            self.assertEqual(hacer(u.propose_marriage("u1")), {"id": "p2"})
            self.assertEqual(hacer(u.search_music("x")), [{"id": "t"}])
            self.assertEqual(hacer(u.get_youtube_music("v")), {"status": "ready"})
            self.assertEqual(hacer(u.get_plus_features()), {"card_color": True})
            self.assertEqual(hacer(u.get_wallet_products()), [{"sku": "s"}])
            self.assertTrue(hacer(u.account_exists("a@b.c")))
        for c in ambos(GlobalCommunitiesModule, respuesta):
            self.assertEqual([x.comId for x in hacer(c.get_popular_communities())], [1])
            self.assertEqual(hacer(c.generate_chat_bubble("t1", b"zip")).bubbleId, "b1")
        for b in ambos(CommunityBlogsModule, respuesta):
            self.assertEqual(hacer(b.get_next_quiz("q1")).blogId, "q2")
            self.assertEqual([x.blogId for x in hacer(b.get_following_blogs())], ["b1"])
        for a in ambos(CommunityAdminModule, respuesta):
            self.assertEqual(hacer(a.approve_join_request("r1")), {"requestId": "r1"})
            self.assertEqual(hacer(a.get_message_templates()), [{"title": "t"}])
        for acm in ambos(AltACMModule, respuesta):
            self.assertEqual(hacer(acm.get_min_info()).comId, 123)
            self.assertEqual(hacer(acm.suggest_topics()), [{"name": "gatos"}])
            self.assertEqual(hacer(acm.get_external_sources()), [{"sourceId": "f1"}])
            self.assertEqual(hacer(acm.add_external_source("@canal")), {"sourceId": "f1"})
            self.assertEqual(hacer(acm.get_review_requests()), [{"status": 1}])
            self.assertEqual(hacer(acm.get_listing_alert()), "lista")
            self.assertEqual(hacer(acm.send_push("hola")), {"pushTaskId": "t1"})
            self.assertTrue(hacer(acm.check_push()))
        for ch in ambos(CommunityChatsModule, respuesta):
            self.assertEqual(hacer(ch.set_chat_tipping("c1")).chatId, "c1")
            self.assertTrue(hacer(ch.can_invite_to_chat("u1")))

    def test_respuestas_vacias(self):
        for u in ambos(GlobalUsersModule, {}):
            self.assertIsNone(hacer(u.get_marriage()))
            self.assertEqual(hacer(u.get_birthday()), {})
        for acm in ambos(AltACMModule, {}):
            self.assertEqual(hacer(acm.get_listing_alert()), "")
            self.assertEqual(hacer(acm.get_push_task("t1")), {})


def que_falle(modulo, error):
    """Las peticiones del módulo lanzan el error del servidor, como hace el cliente de verdad."""
    async def asincrona(*_, **__):
        raise error("{}")

    def sincrona(*_, **__):
        raise error("{}")
    if hasattr(modulo.req, "make_request"):
        modulo.req.make_request = sincrona
    else:
        modulo.req.make_async_request = asincrona
    return modulo


class PruebasRespuestasDeSiONo(unittest.TestCase):
    def test_falsos(self):
        for u in ambos(GlobalUsersModule):
            self.assertFalse(hacer(que_falle(u, exceptions.AccountDoesntExist).account_exists("a@b.c")))
        for clase in (GlobalChatsModule, CommunityChatsModule):
            for ch in ambos(clase):
                self.assertFalse(hacer(que_falle(ch, exceptions.ActionNotAllowed).can_invite_to_chat("u1")))
        for acm in ambos(AltACMModule):
            self.assertFalse(hacer(que_falle(acm, exceptions.InvalidRequest).check_push()))

    def test_otros_errores_no_se_tragan(self):
        for ch in ambos(CommunityChatsModule):
            with self.assertRaises(exceptions.InvalidSession):
                hacer(que_falle(ch, exceptions.InvalidSession).can_invite_to_chat("u1"))

    def test_live_layer_detail_tipo_invalido(self):
        for com in ambos(CommunityModule):
            with self.assertRaises(exceptions.WrongType):
                hacer(com.get_live_layer_detail("no-existe"))

    def test_send_image_spoiler_y_album(self):
        album = {"id": "11111111-1111-1111-1111-111111111111", "index": 0, "size": 2}
        for ch in ambos(CommunityChatsModule, {"message": {"messageId": "m1"}}):
            hacer(ch.send_image("c1", b"jpg", "hola", mentionUserIds=["u1"], spoiler=True, album=album, extensions={"extra": "ok"}))
            metodo, ruta, datos = ch.req.llamadas[-1]
            self.assertEqual((metodo, ruta), ("POST", "/x123/s/chat/thread/c1/message"))
            self.assertEqual(datos["extensions"], {"extra": "ok", "mentionedArray": [{"uid": "u1"}], "altaminoSpoiler": True, "altaminoAlbum": album})
            hacer(ch.send_image("c1", b"jpg"))
            self.assertNotIn("extensions", ch.req.llamadas[-1][2])


if __name__ == "__main__":
    unittest.main()
