"""Tanda 4 del plan (#37): economía y extras. Probado en vivo en la 302 con archivos, carpetas,
stickers y un club de fans de prueba borrados al terminar; aquí, qué ruta y qué datos manda cada función."""

import unittest

from tests.ayudantes import modulo
from zarpa.api._async.communities import GlobalCommunitiesModule
from zarpa.api._async.sub.adm import CommunityAdminModule
from zarpa.api._async.sub.community import CommunityModule
from zarpa.api._async.users import GlobalUsersModule


def llamadas(m):
    return [(metodo, ruta) for metodo, ruta, _ in m.req.llamadas]


def datos(m, i=0):
    return m.req.llamadas[i][2]


class PruebasArchivosCompartidos(unittest.IsolatedAsyncioTestCase):
    async def test_subir_ver_y_borrar(self):
        com = modulo(CommunityModule, {"fileList": [{"fileId": "f1"}], "file": {"fileId": "f1", "title": "t"}})
        self.assertEqual(await com.upload_shared_files(["https://img"], "t", "d1"), [{"fileId": "f1"}])
        await com.upload_shared_files(["https://img"])
        self.assertEqual(await com.get_shared_file("f1"), {"fileId": "f1", "title": "t"})
        await com.get_user_shared_files()
        await com.get_user_shared_files("u1")
        self.assertEqual((await com.rename_shared_file("f1", "t"))["title"], "t")
        await com.delete_shared_files(["f1"])
        self.assertEqual(llamadas(com), [
            ("POST", "/x123/s/shared-folder/files"),
            ("POST", "/x123/s/shared-folder/files"),
            ("GET", "/x123/s/shared-folder/files/f1"),
            ("GET", "/x123/s/shared-folder/files?type=my-uploads&start=0&size=25"),
            ("GET", "/x123/s/shared-folder/files?uid=u1&start=0&size=25"),
            ("POST", "/x123/s/shared-folder/files/f1/title"),
            ("POST", "/x123/s/shared-folder/files/batch-delete"),
        ])
        self.assertEqual((datos(com)["mediaList"], datos(com)["folderId"]), ([[100, "https://img", None]], "d1"))
        self.assertNotIn("folderId", datos(com, 1))
        self.assertEqual(datos(com, 6)["fileIdList"], ["f1"])

    async def test_me_gusta_y_comentarios(self):
        com = modulo(CommunityModule, {"userProfileList": [{"uid": "u1"}], "commentList": [{"commentId": "c1"}], "comment": {"commentId": "c2"}})
        await com.like_shared_file("f1")
        await com.unlike_shared_file("f1")
        self.assertEqual([u.userId for u in await com.get_shared_file_likes("f1")], ["u1"])
        self.assertEqual([c.commentId for c in await com.get_shared_file_comments("f1")], ["c1"])
        self.assertEqual((await com.comment_on_shared_file("f1", "hola", replyTo="c1")).commentId, "c2")
        await com.comment_on_shared_file("f1", "hola")
        await com.delete_shared_file_comment("f1", "c2")
        ruta = "/x123/s/shared-folder/files/f1"
        self.assertEqual(llamadas(com), [
            ("POST", ruta + "/vote"), ("DELETE", ruta + "/vote"), ("GET", ruta + "/voters?start=0&size=25"),
            ("GET", ruta + "/comment?start=0&size=25"), ("POST", ruta + "/comment"), ("POST", ruta + "/comment"),
            ("DELETE", ruta + "/comment/c2"),
        ])
        self.assertEqual((datos(com, 4)["content"], datos(com, 4)["respondTo"]), ("hola", "c1"))
        self.assertNotIn("respondTo", datos(com, 5))

    async def test_carpetas(self):
        com = modulo(CommunityModule, {"folder": {"folderId": "d1"}, "fileList": [{"fileId": "f1"}], "folderList": [{"folderId": "d1"}]})
        self.assertEqual(await com.get_shared_folder("d1"), {"folderId": "d1"})
        self.assertEqual(await com.get_folder_files("d1"), [{"fileId": "f1"}])
        self.assertEqual(await com.get_file_folders("f1"), [{"folderId": "d1"}])
        await com.add_files_to_folder("d1", ["f1"])
        await com.add_files_to_folder("d1", ["f1"], remove=True)
        self.assertEqual([r for _, r in llamadas(com)], [
            "/x123/s/shared-folder/folders/d1",
            "/x123/s/shared-folder/folders/d1/files?start=0&size=25",
            "/x123/s/shared-folder/files/f1/joined-folders",
            "/x123/s/shared-folder/folders/d1/files",
            "/x123/s/shared-folder/folders/d1/files",
        ])
        self.assertEqual([datos(com, i)["action"] for i in (3, 4)], ["add", "remove"])

    async def test_carpetas_del_staff(self):
        adm = modulo(CommunityAdminModule, {})
        await adm.edit_shared_folder("d1", title="t")
        await adm.delete_shared_folder("d1")
        await adm.reorder_shared_folders(["d2", "d1"])
        self.assertEqual(llamadas(adm), [
            ("POST", "/x123/s/shared-folder/folders/d1"),
            ("DELETE", "/x123/s/shared-folder/folders/d1"),
            ("POST", "/x123/s/shared-folder/folders/reorder"),
        ])
        self.assertEqual(datos(adm)["title"], "t")
        self.assertNotIn("description", datos(adm))
        self.assertEqual(datos(adm, 2)["folderIdList"], ["d2", "d1"])


class PruebasStickers(unittest.IsolatedAsyncioTestCase):
    async def test_colecciones(self):
        com = modulo(CommunityModule, {"stickerCollection": {"collectionId": "s1"}, "stickerCollectionList": [{"collectionId": "s1"}]})
        self.assertEqual(await com.create_sticker_collection("n", [{"name": "a", "icon": "https://i"}]), {"collectionId": "s1"})
        self.assertEqual(await com.get_sticker_collection("s1"), {"collectionId": "s1"})
        self.assertEqual(await com.get_my_sticker_collections(), [{"collectionId": "s1"}])
        await com.edit_sticker_collection("s1", name="m")
        await com.activate_sticker_collection("s1")
        await com.activate_sticker_collection("s1", False)
        await com.delete_sticker_collection("s1")
        self.assertEqual(llamadas(com), [
            ("POST", "/x123/s/sticker-collection"),
            ("GET", "/x123/s/sticker-collection/s1?includeStickers=true"),
            ("GET", "/x123/s/sticker-collection?type=my-collection&includeStickers=true&start=0&size=25"),
            ("POST", "/x123/s/sticker-collection/s1"),
            ("POST", "/x123/s/sticker-collection/s1/activate"),
            ("POST", "/x123/s/sticker-collection/s1/deactivate"),
            ("DELETE", "/x123/s/sticker-collection/s1"),
        ])
        self.assertEqual((datos(com)["stickerList"], datos(com)["iconSourceStickerIndex"]), ([{"name": "a", "icon": "https://i"}], 0))
        self.assertEqual(datos(com, 3)["name"], "m")
        self.assertNotIn("description", datos(com, 3))

    async def test_stickers(self):
        com = modulo(CommunityModule, {"sticker": {"stickerId": "k1"}})
        self.assertEqual(await com.add_sticker("s1", "https://i", "a"), {"stickerId": "k1"})
        await com.delete_stickers("s1", ["k1"])
        self.assertEqual(await com.save_sticker("https://i"), {"stickerId": "k1"})
        self.assertEqual(llamadas(com), [
            ("POST", "/x123/s/sticker-collection/s1/stickers"),
            ("POST", "/x123/s/sticker-collection/s1/stickers/batch-delete"),
            ("POST", "/x123/s/sticker/save-as"),
        ])
        self.assertEqual(datos(com, 1)["stickerIdList"], ["k1"])
        self.assertEqual(datos(com, 2)["name"], "Sticker")

    async def test_coleccion_global(self):
        g = modulo(GlobalCommunitiesModule, {"stickerCollection": {"collectionId": "s1"}})
        self.assertEqual(await g.get_global_sticker_collection("s1"), {"collectionId": "s1"})
        self.assertEqual(llamadas(g), [("GET", "/g/s/sticker-collection/s1?includeStickers=true")])


class PruebasClubsDeFans(unittest.IsolatedAsyncioTestCase):
    async def test_ver_y_suscribirse(self):
        com = modulo(CommunityModule, {"fanClub": {"fansStatus": 1}, "fanClubList": [{"uid": "u2"}], "influencerInfo": {"monthlyFee": 10}})
        self.assertEqual(await com.get_fan_club("u1"), {"fansStatus": 1})
        self.assertEqual(await com.get_fan_club_fans("u1"), [{"uid": "u2"}])
        self.assertEqual(await com.get_my_fan_clubs(), [{"uid": "u2"}])
        await com.subscribe_fan_club("u1", autoRenew=True)
        await com.set_fan_club_auto_renew("u1", False)
        await com.unsubscribe_fan_club("u1")
        self.assertEqual(await com.configure_my_fan_club(True, 10), {"monthlyFee": 10})
        ruta = "/x123/s/influencer"
        self.assertEqual(llamadas(com), [
            ("GET", ruta + "/u1"), ("GET", ruta + "/u1/fans?start=0&size=25"), ("GET", ruta + "/fans?start=0&size=25"),
            ("POST", ruta + "/u1/subscribe"), ("POST", ruta + "/u1/config"), ("DELETE", ruta + "/u1/subscribe"),
            ("POST", ruta + "/creator-config"),
        ])
        pago = datos(com, 3)["paymentContext"]
        self.assertTrue(pago["transactionId"])
        self.assertTrue(pago["isAutoRenew"])
        self.assertEqual(datos(com, 4)["paymentContext"], {"isAutoRenew": False})
        self.assertEqual((datos(com, 6)["enabled"], datos(com, 6)["monthlyFee"]), (True, 10))

    async def test_dar_y_quitar_un_club(self):
        adm = modulo(CommunityAdminModule, {})
        await adm.grant_fan_club("u1", 5)
        await adm.revoke_fan_club("u1")
        self.assertEqual(llamadas(adm), [("POST", "/x123/s/influencer/u1"), ("DELETE", "/x123/s/influencer/u1")])
        self.assertEqual(datos(adm)["monthlyFee"], 5)


class PruebasTiendaYCuenta(unittest.IsolatedAsyncioTestCase):
    async def test_tienda(self):
        com = modulo(CommunityModule, {"storeItem": {"refObjectId": "m1"}, "storeItemList": [{"refObjectId": "m2"}]})
        self.assertEqual(await com.buy_store_item("m1", 122), {"refObjectId": "m1"})
        self.assertEqual(await com.get_recommended_store_items("chat-bubble", "m1"), [{"refObjectId": "m2"}])
        await com.get_recommended_store_items()
        g = modulo(GlobalCommunitiesModule, {"storeItem": {"refObjectId": "m1"}})
        await g.buy_global_store_item("m1", 116)
        self.assertEqual(llamadas(com), [
            ("POST", "/x123/s/store/purchase"),
            ("GET", "/x123/s/store/recommend-items?sectionGroupId=chat-bubble&size=25&objectId=m1"),
            ("GET", "/x123/s/store/recommend-items?sectionGroupId=avatar-frame&size=25"),
        ])
        self.assertEqual((datos(com)["objectId"], datos(com)["objectType"]), ("m1", 122))
        self.assertEqual(llamadas(g), [("POST", "/g/s/store/purchase")])

    async def test_cuenta(self):
        g = modulo(GlobalCommunitiesModule, {"productList": [{"sku": "plus"}]})
        await g.reorder_communities([150, 302])
        self.assertEqual(await g.get_membership_products(), [{"sku": "plus"}])
        await g.set_membership_auto_renew(True)
        u = modulo(GlobalUsersModule, {})
        await u.change_amino_id("bigotes")
        self.assertEqual(llamadas(g), [("POST", "/g/s/community/joined/reorder"), ("GET", "/g/s/membership/product/v2"), ("POST", "/g/s/membership/config")])
        self.assertEqual(datos(g)["ndcIdList"], [150, 302])
        self.assertEqual(datos(g, 2)["paymentContext"], {"isAutoRenew": True})
        self.assertEqual(llamadas(u), [("POST", "/g/s/account/change-amino-id")])
        self.assertEqual(datos(u)["aminoId"], "bigotes")
