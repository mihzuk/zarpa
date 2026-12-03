"""Lo que Bigotes hacía a mano y ahora está en la librería: blogs con imágenes, los blogs de un
usuario, subir medios desde bytes, notas de voz y quitar el «escribiendo...»."""

import base64
import io
import unittest

from tests.ayudantes import modulo
from zarpa import exceptions
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.sub.chats import CommunityChatsModule
from zarpa.api._async.sub.community import CommunityModule
from zarpa.utils.media import read_media
from zarpa.ws._async.actions import SocketActions as AccionesAsync
from zarpa.ws.actions import SocketActions as Acciones


class PruebasBlogs(unittest.IsolatedAsyncioTestCase):
    async def test_blog_con_imagenes(self):
        blogs = modulo(CommunityBlogsModule)
        await blogs.post_blog("Título", "Texto", images=["https://img/1.jpg", "https://img/2.jpg"])
        _, _, datos = blogs.req.llamadas[0]
        self.assertEqual(datos["mediaList"], [[100, "https://img/1.jpg", None], [100, "https://img/2.jpg", None]])

    async def test_blog_sin_imagenes_no_manda_media_list(self):
        blogs = modulo(CommunityBlogsModule)
        await blogs.post_blog("Título", "Texto")
        self.assertNotIn("mediaList", blogs.req.llamadas[0][2])

    async def test_blogs_de_un_usuario(self):
        blogs = modulo(CommunityBlogsModule, {"blogList": [{"blogId": "a", "content": "hola"}]})
        lista = await blogs.get_user_blogs("u1", size=10)
        self.assertEqual(blogs.req.llamadas[0][:2], ("GET", "/x123/s/blog?type=user&q=u1&start=0&size=10"))
        self.assertEqual([(b.blogId, b.content) for b in lista], [("a", "hola")])

    async def test_blogs_de_un_usuario_sin_lista(self):
        self.assertEqual(await modulo(CommunityBlogsModule, {"blogList": None}).get_user_blogs("u1"), [])


class PruebasMedios(unittest.IsolatedAsyncioTestCase):
    def test_leer_bytes_o_archivo(self):
        self.assertEqual(read_media(b"abc", "image/png"), (b"abc", "image/png"))
        archivo = io.BytesIO(b"xyz")
        archivo.name = "foto.jpg"
        self.assertEqual(read_media(archivo), (b"xyz", "image/jpeg"))

    def test_bytes_sin_tipo_o_tipo_raro(self):
        with self.assertRaises(exceptions.SpecifyType):
            read_media(b"abc")
        with self.assertRaises(exceptions.SpecifyType):
            read_media(b"abc", "text/plain")
        with self.assertRaises(exceptions.UnsupportedArgumentType):
            read_media(123, "image/png")

    async def test_subir_desde_bytes(self):
        comunidad = modulo(CommunityModule, {"mediaValue": "https://img/subida.jpg"})
        llamadas = []

        async def peticion(metodo, ruta, datos=None, **opciones):
            llamadas.append((metodo, ruta, datos, opciones))
            return await comunidad.req.__class__.make_async_request(comunidad.req, metodo, ruta, datos)
        comunidad.req.make_async_request = peticion
        media = await comunidad.upload_media(b"jpeg", "image/jpeg")
        self.assertEqual(media.mediaValue, "https://img/subida.jpg")
        self.assertEqual(llamadas[0][:3], ("POST", "/g/s/media/upload", b"jpeg"))
        self.assertEqual(llamadas[0][3]["headers"], {"Content-Type": "image/jpeg"})


class PruebasVoz(unittest.IsolatedAsyncioTestCase):
    async def test_nota_de_voz(self):
        chats = modulo(CommunityChatsModule, {"message": {"messageId": "m1"}})
        chats.req.userId = "uid-bot"
        mensaje = await chats.send_voice("c1", b"aac", replyId="m0")
        metodo, ruta, datos = chats.req.llamadas[0]
        self.assertEqual((metodo, ruta), ("POST", "/x123/s/chat/thread/c1/message"))
        self.assertEqual((datos["type"], datos["mediaType"], datos["mediaUploadValueContentType"]), (2, 110, "audio/aac"))
        self.assertEqual(base64.b64decode(datos["mediaUploadValue"]), b"aac")
        self.assertEqual(datos["replyMessageId"], "m0")
        self.assertEqual(mensaje.messageId, "m1")


class _Generador:
    def next(self):
        return "id-1"


class PruebasEscribiendo(unittest.IsolatedAsyncioTestCase):
    def socket(self, clase, asincrono):
        enviados = []
        instancia = object.__new__(clase)
        instancia._id_gen = _Generador()
        if asincrono:
            async def ws_send(req_t, **datos):
                enviados.append((req_t, datos["o"]))
        else:
            def ws_send(req_t, **datos):
                enviados.append((req_t, datos["o"]))
        instancia.ws_send = ws_send
        return instancia, enviados

    async def test_empezar_y_dejar_de_escribir(self):
        ws, enviados = self.socket(AccionesAsync, True)
        await ws.typing("c1", 123)
        await ws.stop_typing("c1", 123)
        await ws.recording("c1", 123)
        await ws.stop_recording("c1", 123)
        self.assertEqual([t for t, _ in enviados], [304, 306, 304, 306])
        self.assertEqual([o["actions"] for _, o in enviados], [["Typing"], ["Typing"], ["Recording"], ["Recording"]])
        for _, o in enviados:
            self.assertEqual((o["threadId"], o["ndcId"], o["target"]), ("c1", 123, "ndc://x123/chat-thread/c1"))

    def test_sincrono_y_sin_comunidad(self):
        ws, enviados = self.socket(Acciones, False)
        ws.stop_typing("c1")
        t, o = enviados[0]
        self.assertEqual((t, o["target"]), (306, "ndc://x0/chat-thread/c1"))
        self.assertNotIn("ndcId", o)


if __name__ == "__main__":
    unittest.main()
