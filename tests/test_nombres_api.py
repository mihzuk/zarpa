"""La API de la 1.0: los objetos usan los nombres de AltAmino (camelCase) y los de antes avisan."""

import unittest
import warnings

from zarpa.objects.resp import Account, AuthData, UserProfile


class PruebasNombres(unittest.TestCase):
    def test_perfil_en_camel_case(self):
        perfil = UserProfile({"uid": "u1", "aminoId": "bigotes", "createdTime": "2026", "onlineStatus": 1})
        self.assertEqual((perfil.aminoId, perfil.createdTime, perfil.onlineStatus), ("bigotes", "2026", 1))

    def test_los_nombres_de_antes_avisan(self):
        perfil = UserProfile({"aminoId": "bigotes"})
        with warnings.catch_warnings(record=True) as avisos:
            warnings.simplefilter("always")
            self.assertEqual(perfil.amino_id, "bigotes")
        self.assertEqual(len(avisos), 1)
        self.assertIs(avisos[0].category, DeprecationWarning)
        self.assertIn(".aminoId", str(avisos[0].message))
        cuenta = Account({"account": {"phoneNumber": "1", "aminoIdEditable": True}})
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.assertEqual((cuenta.phone_number, cuenta.aminoId_editable), ("1", True))
            self.assertIsInstance(AuthData({"userProfile": {"uid": "u"}}).user_profile, UserProfile)

    def test_un_nombre_que_no_existe_sigue_fallando(self):
        with self.assertRaises(AttributeError):
            UserProfile({}).no_existe  # noqa: B018

    def test_cada_alias_apunta_a_un_atributo(self):
        for clase, datos in ((UserProfile, {}), (Account, {"account": {}}), (AuthData, {})):
            objeto = clase(datos)
            for viejo, nuevo in clase._ALIAS.items():
                with self.subTest(clase=clase.__name__, viejo=viejo):
                    self.assertTrue(hasattr(objeto, nuevo) and nuevo in vars(objeto))


class PruebasObjetosEnVezDeDiccionarios(unittest.IsolatedAsyncioTestCase):
    async def test_lo_creado_vuelve_como_objeto(self):
        from tests.ayudantes import modulo
        from zarpa.api._async.communities import GlobalCommunitiesModule
        from zarpa.api._async.sub.adm import CommunityAdminModule
        from zarpa.api._async.sub.altacm import AltACMModule
        from zarpa.api._async.sub.blogs import CommunityBlogsModule
        from zarpa.api._async.sub.community import CommunityModule
        from zarpa.objects import resp
        respuesta = {"comment": {"commentId": "c"}, "community": {"ndcId": 1}, "storeItem": {}, "sticker": {},
                     "stickerCollection": {}, "file": {}, "fileList": [{}], "fanClub": {}, "fanClubList": [{}],
                     "blogCategory": {}, "item": {"itemId": "w"}, "flagList": [{}]}
        casos = [
            (GlobalCommunitiesModule, "comment_on_global_blog", ("b", "hola"), resp.Comment),
            (GlobalCommunitiesModule, "get_global_community_info", (), resp.Community),
            (GlobalCommunitiesModule, "buy_global_store_item", ("o", 1), resp.StoreItem),
            (CommunityModule, "add_sticker", ("c", "icono"), resp.Sticker),
            (CommunityModule, "save_sticker", ("icono",), resp.Sticker),
            (CommunityModule, "buy_store_item", ("o", 1), resp.StoreItem),
            (CommunityModule, "create_sticker_collection", ("n", []), resp.StickerCollection),
            (CommunityModule, "edit_sticker_collection", ("c", "n"), resp.StickerCollection),
            (CommunityModule, "rename_shared_file", ("f", "t"), resp.SharedFile),
            (CommunityModule, "set_fan_club_auto_renew", ("u", True), resp.FanClub),
            (CommunityAdminModule, "create_blog_category", ("t",), resp.BlogCategory),
            (CommunityAdminModule, "edit_blog_category", ("c", "t"), resp.BlogCategory),
            (CommunityBlogsModule, "create_wiki", ("t", "c"), resp.Wiki),
            (CommunityBlogsModule, "fork_wiki", ("w",), resp.Wiki),
            (AltACMModule, "edit_modules", ({},), resp.Community),
            (AltACMModule, "edit_navigation", (), resp.Community),
        ]
        for clase, nombre, argumentos, tipo in casos:
            with self.subTest(nombre):
                self.assertIsInstance(await getattr(modulo(clase, respuesta), nombre)(*argumentos), tipo)
        listas = [(CommunityModule, "upload_shared_files", (["https://x"],), resp.SharedFile),
                  (CommunityModule, "subscribe_fan_club", ("u",), resp.FanClub)]
        for clase, nombre, argumentos, tipo in listas:
            with self.subTest(nombre):
                self.assertIsInstance((await getattr(modulo(clase, respuesta), nombre)(*argumentos))[0], tipo)
        pagina = await modulo(CommunityAdminModule, respuesta).get_reports_page()
        self.assertIsInstance(pagina.items[0], resp.ReportLog)
