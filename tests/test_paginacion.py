"""paginate: recorrer listas por posición (start/size) y por token (Page)."""

import unittest

from tests.ayudantes import PeticionesFalsas, RespuestaFalsa, modulo
from zarpa import Page, paginate
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.sub.chats import CommunityChatsModule


async def todos(iterador):
    return [x async for x in iterador]


class PruebasPorPosicion(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.llamadas = []

    async def miembros(self, tipo="recent", start=0, size=25):
        self.llamadas.append((tipo, start, size))
        return list(range(start, min(start + size, 7)))

    async def test_recorre_todo_y_para_en_la_pagina_corta(self):
        self.assertEqual(await todos(paginate(self.miembros, size=3)), list(range(7)))
        self.assertEqual(self.llamadas, [("recent", 0, 3), ("recent", 3, 3), ("recent", 6, 3)])

    async def test_limite_y_argumentos(self):
        self.assertEqual(await todos(paginate(self.miembros, "online", size=3, limit=4)), [0, 1, 2, 3])
        self.assertEqual([t for t, _, _ in self.llamadas], ["online", "online"])

    async def test_lista_vacia(self):
        async def nada(start=0, size=25):
            return []
        self.assertEqual(await todos(paginate(nada)), [])

    async def test_sin_paginacion_avisa(self):
        async def sin_paginas(chatId):
            return []
        with self.assertRaises(TypeError):
            await todos(paginate(sin_paginas, "c1"))


class PruebasPorToken(unittest.IsolatedAsyncioTestCase):
    async def test_sigue_los_tokens(self):
        paginas = {None: Page([1, 2], "t1"), "t1": Page([3, 4], "t2"), "t2": Page([5], None)}
        pedidos = []

        async def mensajes(chatId, size=25, pageToken=None):
            pedidos.append(pageToken)
            return paginas[pageToken]
        self.assertEqual(await todos(paginate(mensajes, "c1", size=2)), [1, 2, 3, 4, 5])
        self.assertEqual(pedidos, [None, "t1", "t2"])

    async def test_un_token_repetido_no_da_vueltas(self):
        async def siempre_igual(size=25, pageToken=None):
            return Page([1], "mismo")
        self.assertEqual(await todos(paginate(siempre_igual)), [1, 1])

    async def test_mensajes_de_un_chat_por_paginas(self):
        chats = modulo(CommunityChatsModule)
        respuestas = iter([
            {"messageList": [{"messageId": "m1"}, {"messageId": "m2"}], "paging": {"nextPageToken": "a b"}},
            {"messageList": [{"messageId": "m3"}], "paging": {}},
        ])
        rutas = []

        async def peticion(metodo, ruta, datos=None, **opciones):
            rutas.append(ruta)
            return RespuestaFalsa(next(respuestas))
        chats.req.make_async_request = peticion
        ids = [m.messageId async for m in paginate(chats.get_chat_messages_page, "c1", size=2)]
        self.assertEqual(ids, ["m1", "m2", "m3"])
        self.assertNotIn("pageToken", rutas[0])
        self.assertTrue(rutas[1].endswith("&pageToken=a%20b"))

    async def test_las_funciones_de_siempre_devuelven_listas(self):
        blogs = modulo(CommunityBlogsModule, {"blogList": [{"blogId": "a"}], "paging": {"nextPageToken": "t"}})
        lista = await blogs.get_recent_blogs(1)
        self.assertEqual([b.blogId for b in lista], ["a"])
        pagina = await blogs.get_recent_blogs_page(1)
        self.assertEqual((len(pagina), pagina.next_page_token), (1, "t"))
        self.assertIsInstance(blogs.req, PeticionesFalsas)


if __name__ == "__main__":
    unittest.main()
