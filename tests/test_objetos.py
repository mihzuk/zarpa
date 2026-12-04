"""Los errores, los objetos de respuesta, los proxys, el registro y los generadores."""

import inspect
import io
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from zarpa.objects.args import ProxyConfig, ProxyPool, ProxyType, ProxyUsage
from zarpa.objects.resp import FromCode, LinkIdentify
from zarpa.objects.resp.blogs import Blog, QuizQuestion, Wiki
from zarpa.objects.resp.store import AccountSubscription, AminoMembershipInfo, WalletHistoryItem
from zarpa.utils import exceptions as ex
from zarpa.utils.generators import Generator
from zarpa.utils.logger import Logger, loglevel


class PruebasErrores(unittest.TestCase):
    def test_cada_codigo_da_su_error(self):
        for codigo, clase in ex.exceptions_list.items():
            with self.subTest(codigo):
                error = ex._error({"api:statuscode": codigo, "api:message": "m"}, None)
                self.assertIsInstance(error, clase)
                self.assertEqual((error.code, error.message), (codigo, "m"))

    def test_todas_se_pueden_crear(self):
        clases = [c for _, c in inspect.getmembers(ex, inspect.isclass)
                  if issubclass(c, Exception) and c.__module__ == ex.__name__]
        self.assertGreater(len(clases), 100)
        for clase in clases:
            with self.subTest(clase.__name__):
                error = clase("mensaje")
                self.assertEqual(str(error), "mensaje")
                self.assertTrue(isinstance(error, (ex.AminoError, ex.LibraryError)) or clase in (ex.AminoError, ex.LibraryError))

    def test_respuesta_que_no_es_json(self):
        class Rota:
            request = None

            def json(self):
                raise ex.JSONDecodeError("no", "", 0)

            def text(self):
                return "<html>"
        with self.assertRaises(ex.UnknownError) as ctx:
            ex.checkException(Rota())
        self.assertIn("<html>", str(ctx.exception))


class PruebasObjetos(unittest.TestCase):
    def test_wiki(self):
        wiki = Wiki({"item": {"itemId": "w1", "label": "Título", "author": {"uid": "u1"},
                              "extensions": {"props": [{"title": "Edad", "value": "3", "type": 0}],
                                             "style": {"backgroundColor": "#fff"},
                                             "knowledgeBase": {"version": 2, "originalItemId": "w0"}}}})
        self.assertEqual((wiki.wikiId, wiki.title, wiki.author.userId), ("w1", "Título", "u1"))
        self.assertEqual((wiki.labels[0].title, wiki.labels[0].content), ("Edad", "3"))
        self.assertEqual((wiki.backgroundColor, wiki.version, wiki.originalWikiId), ("#fff", 2, "w0"))

    def test_quiz(self):
        pregunta = QuizQuestion({"quizQuestionId": "q1", "title": "¿?", "extensions": {
            "style": {"backgroundMediaList": [[100, "https://fondo", None]]},
            "quizQuestionOptList": [{"optId": "a", "title": "sí", "isCorrect": True}]}})
        self.assertEqual((pregunta.questionId, pregunta.backgroundImage), ("q1", "https://fondo"))
        self.assertEqual((pregunta.answersList[0].answerId, pregunta.answersList[0].isCorrect), ("a", True))
        self.assertIsNone(QuizQuestion({"extensions": {"style": {"backgroundMediaList": []}}}).backgroundImage)
        blog = Blog({"blog": {"blogId": "b1", "quizQuestionList": [{"quizQuestionId": "q1"}]}})
        self.assertEqual(blog.quizQuestionList[0].questionId, "q1")

    def test_enlaces(self):
        enlace = FromCode({"linkInfoV2": {"path": "p", "extensions": {
            "linkInfo": {"objectId": "o1", "objectType": 1, "shareURLShortCode": "corto"},
            "community": {"ndcId": 302}}}})
        self.assertEqual((enlace.objectId, enlace.objectType, enlace.shortUrl, enlace.comId), ("o1", 1, "corto", 302))
        identificado = LinkIdentify({"community": {"ndcId": 1}, "path": "p", "isCurrentUserJoined": True})
        self.assertEqual((identificado.path, identificado.isCurrentUserJoined), ("p", True))

    def test_cartera_y_amino_plus(self):
        movimiento = WalletHistoryItem({"uid": "t1", "changedCoins": 5, "extData": {"description": "Propina"}})
        self.assertEqual((movimiento.transanctionId, movimiento.changedCoins, movimiento.title), ("t1", 5, "Propina"))
        self.assertTrue(AminoMembershipInfo({"accountMembershipEnabled": True}).accountMembershipEnabled)
        self.assertEqual(AccountSubscription({"storeSubscriptionItemList": [1]}).subscriptionItemList, [1])


class PruebasProxys(unittest.TestCase):
    def test_desde_url_y_usos(self):
        socks = ProxyConfig.from_url("socks5://usuario:clave@10.0.0.1:1080", usage=ProxyUsage.WS)
        self.assertEqual((socks.proxy_type, socks.username, socks.port), (ProxyType.SOCKS5, "usuario", 1080))
        self.assertEqual(socks.url, "socks5://usuario:clave@10.0.0.1:1080")
        self.assertNotIn("clave", repr(socks))
        self.assertIsNone(socks.for_httpx())
        self.assertIsNone(socks.for_aiohttp())
        self.assertIsNone(socks.for_aiohttp(True))  #socks no va por la URL de aiohttp
        self.assertEqual(socks.for_websocket()["http_proxy_auth"], ("usuario", "clave"))
        with self.assertRaises(ValueError):
            ProxyConfig.from_url("http://sin-puerto")

    def test_http(self):
        http = ProxyConfig("10.0.0.2", 8080, usage=ProxyUsage.HTTP)
        self.assertEqual((http.for_httpx(), http.for_aiohttp()), ("http://10.0.0.2:8080", "http://10.0.0.2:8080"))
        self.assertIsNone(http.for_websocket())
        self.assertNotIn("http_proxy_auth", ProxyConfig("10.0.0.2", 8080).for_websocket())

    def test_grupo(self):
        http = ProxyConfig("10.0.0.2", 8080, usage=ProxyUsage.HTTP)
        grupo = ProxyPool().add(http)
        self.assertEqual((len(grupo), list(grupo)), (1, [http]))
        self.assertIs(grupo.random(ProxyUsage.HTTP), http)
        self.assertIsNone(grupo.random(ProxyUsage.WS))


class PruebasConector(unittest.IsolatedAsyncioTestCase):
    async def test_conector_de_aiohttp(self):
        socks = ProxyConfig.from_url("socks5://10.0.0.1:1080", usage=ProxyUsage.WS)
        self.assertIsNone(socks.for_aiohttp_connector(ProxyUsage.HTTP))
        conector = socks.for_aiohttp_connector(ProxyUsage.WS)
        self.assertIsNotNone(conector)
        await conector.close()


class PruebasRegistro(unittest.TestCase):
    def test_niveles_y_archivo(self):
        registro = Logger(level=loglevel.DEBUG)
        salida = io.StringIO()
        registro.console_handler.setStream(salida)
        registro.debug("depurar")
        registro.info("info")
        registro.warning("aviso")
        registro.error("error")
        registro.critical("grave")
        registro.set_level(loglevel.ERROR)
        registro.info("no sale")
        texto = salida.getvalue()
        for palabra in ("depurar", "info", "aviso", "error", "grave"):
            self.assertIn(palabra, texto)
        self.assertNotIn("no sale", texto)
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = Path(carpeta) / "zarpa.log"
            registro.enable_file_logging(str(archivo))
            registro.error("al archivo")
            registro.file_handler.close()
            registro.disable_file_logging()
            registro.disable_file_logging()
            self.assertIn("al archivo", archivo.read_text(encoding="utf-8"))
        with redirect_stderr(io.StringIO()):
            Logger(level=loglevel.DISABLE).critical("nada")


class PruebasGeneradores(unittest.TestCase):
    def test_utilidades(self):
        self.assertEqual(Generator.b64_to_bytes(Generator.bytes_to_b64(b"hola")), "hola")
        self.assertIsInstance(Generator.clientrefid(), int)
        self.assertEqual(Generator.gen_deviceId("semilla"), Generator.gen_deviceId(b"semilla"))
        self.assertIn("iPhone", Generator.gen_userAgent())

    def test_json_minify(self):
        texto = '{\n  "a": "con espacio", // comentario\n  /* largo */ "b": "\\"x\\"" \r\n}'
        self.assertEqual(Generator.json_minify(texto), '{"a":"con espacio","b":"\\"x\\""}')
        conservado = Generator.json_minify(texto, strip_space=False)
        self.assertEqual(len(conservado), len(texto))
        self.assertNotIn("comentario", conservado)


if __name__ == "__main__":
    unittest.main()
