"""Tanda 3 del plan (#37): staff y comunidad. Probado en vivo en la 302 con blogs, quizzes,
categorías y wikis de prueba borrados al terminar; aquí, qué ruta y qué datos manda cada función."""

import io
import unittest

from tests.ayudantes import modulo
from zarpa.api._async.communities import GlobalCommunitiesModule
from zarpa.api._async.sub.adm import CATALOG_ROOT, CommunityAdminModule
from zarpa.api._async.sub.altacm import AltACMModule
from zarpa.api._async.sub.community import CommunityModule
from zarpa.api._async.sub.users import CommunityUsersModule


def llamadas(m):
    return [(metodo, ruta) for metodo, ruta, _ in m.req.llamadas]


def datos(m, i=0):
    return m.req.llamadas[i][2]


class PruebasReportes(unittest.IsolatedAsyncioTestCase):
    async def test_reportar(self):
        com = modulo(CommunityModule, {})
        await com.report("b1", 1, 2, "spam")
        await com.report("m1", 7, parentId="c1", parentType=12)
        self.assertEqual(llamadas(com), [("POST", "/x123/s/flag")] * 2)
        self.assertEqual({k: datos(com)[k] for k in ("objectId", "objectType", "flagType", "message")}, {"objectId": "b1", "objectType": 1, "flagType": 2, "message": "spam"})
        self.assertNotIn("parentId", datos(com))
        self.assertEqual((datos(com, 1)["parentId"], datos(com, 1)["parentType"], datos(com, 1)["flagType"]), ("c1", 12, 200))

    async def test_reportar_en_global(self):
        g = modulo(GlobalCommunitiesModule, {})
        await g.report_global("b1", 1, 5)
        self.assertEqual(llamadas(g), [("POST", "/g/s/g-flag")])
        self.assertEqual(datos(g)["flagType"], 5)

    async def test_historial_y_resolver(self):
        adm = modulo(CommunityAdminModule, {"flagLogList": [{"flagType": 200}]})
        self.assertEqual(await adm.get_report_logs("b1"), [{"flagType": 200}])
        await adm.resolve_reports("b1", dismiss=True, message="nada")
        await adm.resolve_reports("b1")
        self.assertEqual(llamadas(adm), [
            ("GET", "/x123/s/flag/target-object/b1/flag-logs?start=0&size=25"),
            ("POST", "/x123/s/flag/target-object/b1/resolved"),
            ("POST", "/x123/s/flag/target-object/b1/resolved"),
        ])
        self.assertEqual((datos(adm, 1)["resolveType"], datos(adm, 1)["resolveMessage"]), (0, "nada"))
        self.assertEqual(datos(adm, 2)["resolveType"], 1)


class PruebasAccionesDelStaff(unittest.IsolatedAsyncioTestCase):
    async def test_accion_generica(self):
        adm = modulo(CommunityAdminModule, {})
        await adm.admin_action("blog", "b1", 110, 9, "motivo")
        await adm.admin_action("chat/thread", "c1", 116)
        self.assertEqual(llamadas(adm), [("POST", "/x123/s/blog/b1/admin"), ("POST", "/x123/s/chat/thread/c1/admin")])
        self.assertEqual((datos(adm)["adminOpName"], datos(adm)["adminOpValue"], datos(adm)["adminOpNote"]), (110, 9, {"content": "motivo"}))
        self.assertNotIn("adminOpValue", datos(adm, 1))
        self.assertEqual(datos(adm, 1)["adminOpNote"], {})

    async def test_mover_de_categoria_y_mejores_quizzes(self):
        adm = modulo(CommunityAdminModule, {})
        await adm.move_blog_to_category("b1", "cat")
        await adm.set_best_quiz("q1")
        await adm.set_best_quiz("q1", False)
        self.assertEqual([(d["adminOpName"], d.get("adminOpValue")) for _, _, d in adm.req.llamadas], [(103, "cat"), (240, None), (241, None)])
        self.assertEqual(llamadas(adm)[1], ("POST", "/x123/s/blog/q1/admin"))

    async def test_ordenar_destacados(self):
        adm = modulo(CommunityAdminModule, {})
        await adm.reorder_featured_blogs(["b2", "b1"])
        await adm.reorder_featured_users(["u1"])
        self.assertEqual(llamadas(adm), [("POST", "/x123/s/feed/featured/reorder"), ("POST", "/x123/s/user-profile/featured/reorder")])
        self.assertEqual(datos(adm)["objectIdList"], ["b2", "b1"])
        self.assertEqual(datos(adm, 1)["uidList"], ["u1"])

    async def test_catalogo(self):
        adm = modulo(CommunityAdminModule, {})
        await adm.reorder_catalog_categories(["a", "b"])
        await adm.reorder_catalog_wikis("a", ["w1", "w2"])
        await adm.move_catalog_wikis("a", ["w1"], "b")
        await adm.remove_from_category("b", ["w1"])
        self.assertEqual([r for _, r in llamadas(adm)], [
            f"/x123/s/item-category/{CATALOG_ROOT}/position",
            "/x123/s/item-category/a/item-position",
            "/x123/s/item-category/a/item-move",
            "/x123/s/item-category/b/item-remove",
        ])
        self.assertEqual(datos(adm)["itemCategoryIdList"], ["a", "b"])
        self.assertEqual(datos(adm, 2)["destinationCategoryId"], "b")
        self.assertEqual(datos(adm, 3)["itemIdList"], ["w1"])


class PruebasCuentaEnLaComunidad(unittest.IsolatedAsyncioTestCase):
    async def test_normas_y_estado(self):
        com = modulo(CommunityModule, {"officialGuideline": {"content": "normas"}, "hasCheckInToday": True, "api:statuscode": 0})
        self.assertEqual(await com.get_official_guidelines(), {"content": "normas"})
        self.assertEqual(await com.get_my_status(), {"officialGuideline": {"content": "normas"}, "hasCheckInToday": True})
        self.assertEqual(llamadas(com), [("GET", "/x123/s/community/official-guideline?language=es"), ("GET", "/x123/s/community/general-check")])

    async def test_check_in(self):
        com = modulo(CommunityModule, {"consecutiveCheckInDays": 3, "brokenStreaks": 1, "checkInHistory": {"hasCheckInToday": True}})
        self.assertEqual(await com.get_check_in_stats(), {"consecutiveCheckInDays": 3, "brokenStreaks": 1})
        await com.get_check_in_stats("u1", 60)
        self.assertEqual(await com.get_check_in_history(100), {"hasCheckInToday": True})
        await com.get_check_in_history(100, 200)
        await com.repair_check_in()
        self.assertEqual([r for _, r in llamadas(com)], [
            "/x123/s/check-in/stats/yo?timezone=0",
            "/x123/s/check-in/stats/u1?timezone=60",
            "/x123/s/check-in/history?startTime=100&timezone=0",
            "/x123/s/check-in/history?startTime=100&timezone=0&stopTime=200",
            "/x123/s/check-in/repair",
        ])
        self.assertEqual(datos(com, 4)["repairMethod"], 1)

    async def test_notificaciones(self):
        com = modulo(CommunityModule, {})
        await com.delete_notification("n1")
        await com.clear_notifications()
        g = modulo(GlobalCommunitiesModule, {})
        await g.delete_global_notification("n1")
        await g.clear_global_notifications()
        self.assertEqual(llamadas(com), [("DELETE", "/x123/s/notification/n1"), ("DELETE", "/x123/s/notification")])
        self.assertEqual(llamadas(g), [("DELETE", "/g/s/notification/n1"), ("DELETE", "/g/s/notification")])

    async def test_acceso_rapido(self):
        com = modulo(CommunityModule, {"userProfileList": [{"uid": "u1"}]})
        self.assertEqual([u.userId for u in await com.get_quick_access()], ["u1"])
        await com.add_to_quick_access("u1")
        await com.reorder_quick_access(["u1"])
        await com.remove_from_quick_access("u1")
        ruta = "/x123/s/user-group/quick-access"
        self.assertEqual(llamadas(com), [("GET", ruta + "?start=0&size=20"), ("POST", ruta + "/u1"), ("POST", ruta + "/position"), ("DELETE", ruta + "/u1")])
        self.assertEqual(datos(com, 2)["uidList"], ["u1"])

    async def test_logros(self):
        users = modulo(CommunityUsersModule, {"achievements": {"numberOfPostsCreated": 2}})
        self.assertEqual(await users.get_achievements("u1"), {"numberOfPostsCreated": 2})
        self.assertEqual(llamadas(users), [("GET", "/x123/s/user-profile/u1/achievements")])


class PruebasMarcadoresGlobales(unittest.IsolatedAsyncioTestCase):
    async def test_poner_ver_y_quitar(self):
        g = modulo(GlobalCommunitiesModule, {"bookmarkList": [{"refObjectId": "b1"}]})
        await g.add_global_bookmark("b1")
        self.assertEqual(await g.get_global_bookmarks(), [{"refObjectId": "b1"}])
        await g.remove_global_bookmark("b1")
        self.assertEqual(llamadas(g), [("POST", "/g/s/bookmark"), ("GET", "/g/s/bookmark?start=0&size=20"), ("DELETE", "/g/s/bookmark/b1")])
        self.assertEqual((datos(g)["objectId"], datos(g)["objectType"]), ("b1", 1))


class PruebasACM(unittest.IsolatedAsyncioTestCase):
    async def test_lecturas(self):
        acm = modulo(AltACMModule, {"communityIdList": [302], "themeColor": "#000", "schema": {"post": {}}})
        self.assertEqual(await acm.get_moderated_communities(), [302])
        self.assertEqual((await acm.get_theme_pack())["themeColor"], "#000")
        self.assertEqual(await acm.get_modules_schema(), {"post": {}})
        self.assertEqual(llamadas(acm), [
            ("GET", "/altacm/s/user-profile/yo/moderated-communities"),
            ("POST", "/altacm/s/community/x123/theme-pack"),
            ("GET", "/altacm/s/community/x123/modules/schema"),
        ])

    async def test_subir_tema(self):
        acm = modulo(AltACMModule, {"mediaValue": "https://media/x123-rev2.ndthemepack"})
        zip_tema = b"PK\x03\x04tema"
        self.assertEqual((await acm.upload_theme_pack(zip_tema)).mediaValue, "https://media/x123-rev2.ndthemepack")
        self.assertEqual(acm.req.llamadas, [("POST", "/x123/s/media/upload/target/theme", zip_tema)])
        #también con el zip abierto como archivo
        await acm.upload_theme_pack(io.BytesIO(zip_tema))
        self.assertEqual(datos(acm, 1), zip_tema)

    async def test_modulos_y_menu(self):
        acm = modulo(AltACMModule, {"community": {"ndcId": 123}})
        self.assertEqual(await acm.edit_modules({"chat": {"enabled": True}}), {"ndcId": 123})
        await acm.edit_navigation(top=[{"id": "guidelines"}])
        self.assertEqual(datos(acm)["modules"], {"chat": {"enabled": True}})
        self.assertEqual(datos(acm, 1)["sidepanelTopNav"], [{"id": "guidelines"}])
        self.assertNotIn("homepageNav", datos(acm, 1))
        self.assertEqual([r for _, r in llamadas(acm)], ["/altacm/s/community/x123/modules", "/altacm/s/community/x123/navigation"])

    async def test_paginas(self):
        acm = modulo(AltACMModule, {"page": {"id": "p1"}})
        self.assertEqual(await acm.add_page("https://ejemplo.com", "Título"), {"id": "p1"})
        await acm.remove_page("p1")
        self.assertEqual(llamadas(acm), [("POST", "/altacm/s/community/x123/page"), ("DELETE", "/altacm/s/community/x123/page/p1")])
        self.assertEqual((datos(acm)["url"], datos(acm)["originalTitle"]), ("https://ejemplo.com", "Título"))
