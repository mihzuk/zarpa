"""Los objetos de la tienda, stickers, burbujas, propinas, visitas, categorías, carpeta compartida,
clubs de fans, reportes y avisos: leen bien las claves de AltAmino y siguen siendo diccionarios."""

import unittest
from unittest import mock

from zarpa import AsyncClient
from zarpa.objects import resp

DISPOSITIVO = "19" + "0" * 80
PERFIL = {"uid": "u1", "nickname": "Ana"}


class PruebasLectura(unittest.TestCase):
    def test_tienda(self):
        articulo = resp.StoreItem({"refObjectId": "f1", "refObjectType": 122, "itemBasicInfo": {"name": "Marco", "icon": "i"},
                                   "itemRestrictionInfo": {"restrictType": 2, "restrictValue": 50}})
        self.assertEqual((articulo.objectId, articulo.objectType, articulo.name, articulo.price), ("f1", 122, "Marco", 50))
        seccion = resp.StoreSection({"storeSectionId": "s1", "name": "Marcos", "allItemsCount": 3,
                                     "previewStoreItemList": [{"refObjectId": "f1"}]})
        self.assertEqual((seccion.sectionId, seccion.itemsCount, seccion.previewItems[0].objectId), ("s1", 3, "f1"))

    def test_stickers(self):
        coleccion = resp.StickerCollection({"collectionId": "c1", "name": "Gatos", "ndcId": 302, "price": 10,
                                            "ownerType": 1, "author": PERFIL,
                                            "stickerList": [{"stickerId": "s1", "stickerCollectionId": "c1"}]})
        self.assertEqual((coleccion.collectionId, coleccion.name, coleccion.title, coleccion.comId), ("c1", "Gatos", "Gatos", 302))
        self.assertEqual((coleccion.price, coleccion.ownerType, coleccion.author.userId), (10, 1, "u1"))
        self.assertEqual((coleccion.stickers[0].stickerId, coleccion.stickers[0].collectionId), ("s1", "c1"))
        self.assertEqual(resp.StickerCollection({"restrictionInfo": {"ownerType": 2}, "ownerType": 1}).ownerType, 2)

    def test_burbujas_y_marcos(self):
        burbuja = resp.ChatBubble({"bubbleId": "b1", "templateId": "t1", "config": {"color": "#fff"}, "isActivated": True})
        self.assertEqual((burbuja.bubbleId, burbuja.templateId, burbuja.config["color"], burbuja.isActivated), ("b1", "t1", "#fff", True))
        plantilla = resp.ChatBubbleTemplate({"templateId": "t1", "materialUrl": "m", "ndcId": 0})
        self.assertEqual((plantilla.templateId, plantilla.materialUrl, plantilla.comId), ("t1", "m", 0))
        marco = resp.AvatarFrame({"frameId": "f1", "frameType": 0, "resourceUrl": "r"})
        self.assertEqual((marco.frameId, marco.frameType, marco.resourceUrl), ("f1", 0, "r"))

    def test_gente(self):
        propina = resp.Tipper({"tipper": PERFIL, "totalTippedCoins": 5.0})
        self.assertEqual((propina.userId, propina.user.nickname, propina.totalCoins), ("u1", "Ana", 5.0))
        visita = resp.Visitor({"profile": PERFIL, "visitTime": "hoy"})
        self.assertEqual((visita.userId, visita.visitTime), ("u1", "hoy"))
        capa = resp.LiveLayer({"topic": "ndtopic:x302:online-members", "userProfileCount": 2, "userProfileList": [PERFIL]})
        self.assertEqual((capa.usersCount, capa.users[0].userId), (2, "u1"))
        club = resp.FanClub({"targetUid": "u1", "targetUserProfile": PERFIL, "fansStatus": 1, "ndcId": 302})
        self.assertEqual((club.userId, club.user.nickname, club.isFan, club.comId), ("u1", "Ana", True, 302))
        self.assertFalse(resp.FanClub({"fansStatus": 0}).isFan)
        fan = resp.Fan({"uid": "u2", "fansUserProfile": {"uid": "u2"}})
        self.assertEqual((fan.userId, fan.user.userId), ("u2", "u2"))

    def test_categorias(self):
        blog = resp.BlogCategory({"categoryId": "c1", "label": "Noticias", "blogsCount": 4})
        self.assertEqual((blog.categoryId, blog.title, blog.blogsCount), ("c1", "Noticias", 4))
        catalogo = resp.CatalogCategory({"itemCategory": {"categoryId": "c1", "label": "Mobs", "itemsCount": 2},
                                         "itemCategoryList": [{"categoryId": "c2", "parentCategoryId": "c1"}],
                                         "itemList": [{"itemId": "w1", "label": "Creeper"}]})
        self.assertEqual((catalogo.category.title, catalogo.category.wikisCount), ("Mobs", 2))
        self.assertEqual(catalogo.subcategories[0].parentCategoryId, "c1")
        self.assertEqual((catalogo.wikis[0].wikiId, catalogo.wikis[0].title), ("w1", "Creeper"))
        self.assertEqual(catalogo["itemCategory"]["label"], "Mobs")

    def test_lo_demas(self):
        self.assertEqual(resp.Reaction({"key": "k", "count": 3}).count, 3)
        marcador = resp.Bookmark({"refObjectId": "b1", "refObjectType": 1, "refObject": {"title": "t"}})
        self.assertEqual((marcador.objectId, marcador.objectType, marcador.object["title"]), ("b1", 1, "t"))
        archivo = resp.SharedFile({"fileId": "f1", "title": "foto", "author": PERFIL})
        self.assertEqual((archivo.fileId, archivo.author.userId), ("f1", "u1"))
        carpeta = resp.SharedFolder({"folderId": "d1", "filesCount": 7})
        self.assertEqual((carpeta.folderId, carpeta.filesCount), ("d1", 7))
        reporte = resp.ReportLog({"objectId": "o1", "flagType": 4, "reporterUid": "u1", "reporter": PERFIL})
        self.assertEqual((reporte.objectId, reporte.flagType, reporte.reporter.userId), ("o1", 4, "u1"))
        aviso = resp.Notice({"noticeId": "n1", "title": "Aviso", "type": 1})
        self.assertEqual((aviso.noticeId, aviso.title, aviso.type), ("n1", "Aviso", 1))
        ajuste = resp.PushSetting({"ndc_id": 302, "pushEnabled": False})
        self.assertEqual((ajuste.comId, ajuste.pushEnabled), (302, False))

    def test_siguen_siendo_diccionarios(self):
        datos = {"refObjectId": "f1", "itemBasicInfo": {"name": "Marco"}}
        articulo = resp.StoreItem(datos)
        self.assertEqual(articulo, datos)
        self.assertEqual(articulo["itemBasicInfo"]["name"], "Marco")
        self.assertEqual(articulo.get("nada", 1), 1)
        self.assertEqual(resp.Tipper({}).userId, None)


class Respuesta:
    def __init__(self, datos):
        self.datos = datos

    async def json(self):
        return self.datos


class PruebasFunciones(unittest.IsolatedAsyncioTestCase):
    async def pedir(self, funcion, datos, *args):
        cliente = AsyncClient(deviceId=DISPOSITIVO, socket_enable=False)
        sub = cliente.get_community_client(302) if not funcion.startswith("g:") else cliente
        funcion = funcion.removeprefix("g:")
        with mock.patch.object(cliente.req, "make_async_request", mock.AsyncMock(return_value=Respuesta(datos))):
            return await getattr(sub, funcion)(*args)

    async def test_devuelven_objetos(self):
        casos = [
            ("g:get_store_items", {"storeItemList": [{"refObjectId": "f1"}]}, resp.StoreItem),
            ("g:get_global_avatar_frames", {"avatarFrameList": [{"frameId": "f1"}]}, resp.AvatarFrame),
            ("g:get_store_stickers", {"stickerCollectionList": [{"collectionId": "c1"}]}, resp.StickerCollection),
            ("g:get_global_blog_likes", {"userProfileList": [PERFIL]}, resp.UserProfile),
            ("get_chat_bubbles", {"chatBubbleList": [{"bubbleId": "b1"}]}, resp.ChatBubble),
            ("get_notices", {"noticeList": [{"noticeId": "n1"}]}, resp.Notice),
            ("get_visitors", {"visitors": [{"profile": PERFIL}]}, resp.Visitor),
            ("get_wiki_categories", {"itemCategoryList": [{"categoryId": "c1"}]}, resp.WikiCategory),
        ]
        for funcion, datos, clase in casos:
            with self.subTest(funcion):
                lista = await self.pedir(funcion, datos, *(["b1"] if funcion.endswith("likes") else []))
                self.assertIsInstance(lista[0], clase)
                self.assertEqual(lista, next(iter(datos.values())))
        self.assertEqual(await self.pedir("get_notices", {}), [])

    async def test_uno_solo(self):
        burbuja = await self.pedir("get_chat_bubble", {"chatBubble": {"bubbleId": "b1"}}, "b1")
        self.assertEqual(burbuja.bubbleId, "b1")
        vacia = await self.pedir("get_chat_bubble", {}, "b1")
        self.assertIsNone(vacia.bubbleId)
        catalogo = await self.pedir("get_catalog_category", {"itemCategory": {"label": "Mobs"}, "itemList": []}, "c1")
        self.assertEqual((catalogo.category.title, catalogo.wikis), ("Mobs", []))


if __name__ == "__main__":
    unittest.main()
