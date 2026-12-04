"""Lo que quedaba sin probar fuera de la API: clientes, registro, objetos, utilidades y eventos."""

import asyncio
import importlib
import io
import logging
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import aiofiles

import zarpa
from tests.ayudantes import PeticionesFalsas, PeticionesSincronas
from tests.test_requester import nuevo
from zarpa import exceptions, paginate, paginate_sync
from zarpa.clients._async.client import Client as ClienteAsync
from zarpa.clients.client import Client
from zarpa.clients.sub_client import SubClient
from zarpa.objects.args import ProxyConfig, ProxyType, wsEvent
from zarpa.objects.resp import Chat, ChatMessages, Event
from zarpa.objects.resp.communities import RankingTableList
from zarpa.utils import log
from zarpa.utils.exceptions import checkAsyncException
from zarpa.utils.generators import Generator, WSIdGenerator
from zarpa.utils.logger import Logger
from zarpa.utils.network import connection_failed
from zarpa.utils.pagination import Page
from zarpa.utils.requester import _is_expected_content_type
from zarpa.utils.state import AsyncSafeState, ThreadSafeState
from zarpa.ws._async.actions import SocketActions as AccionesAsync
from zarpa.ws._async.router import AsyncRouter
from zarpa.ws.actions import SocketActions
from zarpa.ws.handler import MessageHandler
from zarpa.ws.router import Router


def cliente(clase, respuesta):
    c = clase(deviceId="19" + "0" * 80, socket_enable=False)
    falsas = (PeticionesFalsas if clase is ClienteAsync else PeticionesSincronas)(respuesta)
    falsas.proxy = None
    c.req = falsas
    return c


def hacer(resultado):
    return asyncio.run(resultado) if asyncio.iscoroutine(resultado) else resultado


class PruebasPaquete(unittest.TestCase):
    def test_nivel_y_registro_en_archivo(self):
        nivel = log.logger.level
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = str(Path(carpeta) / "zarpa.log")
            try:
                zarpa.set_log_level(logging.WARNING)
                self.assertEqual(log.logger.level, logging.WARNING)
                manejadores = len(log.logger.handlers)
                zarpa.enable_file_logging(archivo)
                self.assertEqual(len(log.logger.handlers), manejadores + 1)
                zarpa.disable_file_logging()
                zarpa.disable_file_logging()  #dos veces no quita otro manejador
                self.assertEqual(len(log.logger.handlers), manejadores)
            finally:
                for manejador in log.logger.handlers:
                    if isinstance(manejador, logging.FileHandler):
                        manejador.close()
                log.logger.setLevel(nivel)

    def test_registro_en_archivo_desde_el_principio(self):
        #Logger usa el mismo logging.Logger que zarpa: se deja como estaba
        nivel, manejadores = log.logger.level, list(log.logger.handlers)
        self.addCleanup(lambda: (log.logger.setLevel(nivel), setattr(log.logger, "handlers", manejadores)))
        with tempfile.TemporaryDirectory() as carpeta:
            registro = Logger(log_to_file=True, log_file=str(Path(carpeta) / "a.log"))
            self.assertIn(registro.file_handler, registro.logger.handlers)
            registro.logger.removeHandler(registro.file_handler)
            registro.logger.removeHandler(registro.console_handler)
            registro.file_handler.close()

    def test_version_sin_instalar(self):
        try:
            with mock.patch("importlib.metadata.version", side_effect=importlib.metadata.PackageNotFoundError):
                importlib.reload(zarpa)
            self.assertRegex(zarpa.__version__, r"^\d+\.\d+\.\d+")
        finally:
            importlib.reload(zarpa)


class PruebasClientes(unittest.TestCase):
    def test_ajustes_de_la_conexion(self):
        for clase in (ClienteAsync, Client):
            c = cliente(clase, {})
            proxy = ProxyConfig("1.2.3.4", 8080)
            c.proxy = proxy
            self.assertIs(c.proxy, proxy)
            c.set_proxy(None)
            self.assertIsNone(c.proxy)
            c.req.deviceId = "19" + "0" * 80
            c.set_device("19" + "1" * 80)
            c.update_device()
            self.assertNotEqual(c.req.deviceId, "19" + "1" * 80)
            c.set_language("pt", "BR")
            c.set_user_agent("prueba")
            self.assertEqual((c.language, c.req.accept_language, c.user_agent), ("pt", "pt-BR", "prueba"))

    def test_sin_dispositivo_genera_uno_y_avisa(self):
        for clase in (ClienteAsync, Client):
            with mock.patch.object(log, "warning") as aviso:
                c = clase(socket_enable=False)
            self.assertTrue(c.req.deviceId)
            self.assertIn(c.req.deviceId, aviso.call_args[0][0])

    def test_enlaces(self):
        for clase in (ClienteAsync, Client):
            c = cliente(clase, {"linkInfoV2": {"extensions": {"linkInfo": {"objectId": "b1", "ndcId": 302}}}})
            desde_id = hacer(c.get_from_id("b1", 1, comId=302))
            hacer(c.get_from_id("b1", 1))
            hacer(c.get_from_link("http://altamino.top/c/minecraft"))
            self.assertEqual((desde_id.objectId, desde_id.comId), ("b1", 302))
            rutas = [r for _, r, _ in c.req.llamadas]
            self.assertEqual(rutas, ["/g/s-x302/link-resolution", "/g/s/link-resolution",
                                     "/g/s/link-resolution?q=http://altamino.top/c/minecraft"])

    def test_comunidad_por_su_amino_id(self):
        c = cliente(Client, {"linkInfoV2": {"extensions": {"linkInfo": {"ndcId": 302}}}})
        self.assertEqual(SubClient(c, aminoId="minecraft").comId, 302)

    def test_subir_imagen(self):
        c = cliente(Client, {"mediaValue": "https://a.png"})
        self.assertEqual(c.upload_media(b"\x89PNG", "image/png").mediaValue, "https://a.png")
        self.assertEqual(c.req.llamadas[0][:2], ("POST", "/g/s/media/upload"))


class PruebasSubirConAiofiles(unittest.IsolatedAsyncioTestCase):
    async def test_el_tipo_sale_del_nombre(self):
        c = cliente(ClienteAsync, {"mediaValue": "https://a.png"})
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "gato.png"
            ruta.write_bytes(b"\x89PNG")
            async with aiofiles.open(ruta, "rb") as archivo:
                subida = await c.upload_media(archivo)
        self.assertEqual(subida.mediaValue, "https://a.png")
        self.assertEqual(c.req.llamadas[0][2], b"\x89PNG")


class PruebasObjetos(unittest.TestCase):
    def test_fondo_de_chat_raro(self):
        self.assertIsNone(Chat({"thread": {"extensions": {"bm": 5}}}).backgroundImage)
        self.assertIsNone(Chat({"thread": {"extensions": {"bm": []}}}).backgroundImage)

    def test_mensajes_de_un_chat_y_ranking(self):
        mensajes = ChatMessages({"messageList": [{"messageId": "m1"}], "paging": {"nextPageToken": "t2"}})
        self.assertEqual(([m.messageId for m in mensajes.messageList], mensajes.nextPageToken, mensajes.prevPageToken), (["m1"], "t2", None))
        fila = RankingTableList({"title": "Leyenda", "level": 20, "reputation": 9000, "id": "r1"})
        self.assertEqual((fila.title, fila.level, fila.reputation, fila.id), ("Leyenda", 20, 9000, "r1"))


class PruebasUtilidades(unittest.TestCase):
    def test_minificar_json_sin_quitar_espacios(self):
        self.assertEqual(Generator.json_minify('{"a": 1}\n', strip_space=False), '{"a": 1}\n')
        self.assertEqual(Generator.json_minify('{"a": 1 /* nota */}\n// fin\n'), '{"a":1}')

    def test_tipo_de_contenido(self):
        self.assertTrue(_is_expected_content_type("text/plain; charset=utf-8", "text/plain"))
        self.assertTrue(_is_expected_content_type("application/problem+json", "application/json"))

    def test_mensajes_de_red(self):
        import ssl
        self.assertIn("TLS", str(connection_failed(ssl.SSLError("certificado"), "https://a.top/x")))
        self.assertIn("too long", str(connection_failed(TimeoutError(), "https://a.top/x")))

    def test_el_estado_limpia_lo_caducado(self):
        estado = ThreadSafeState()
        estado.set("a", 1, ttl=60)
        estado.set("b", 2, ttl=60)
        with mock.patch("zarpa.utils.state.time", return_value=10**12):
            estado._cleanup_all()
        self.assertEqual((estado.get("a"), estado.get("b")), (None, None))

    def test_el_estado_asincrono_limpia_lo_caducado(self):
        async def probar():
            estado = AsyncSafeState()
            await estado.set("a", 1, ttl=60)
            with mock.patch("zarpa.utils.state.time", return_value=10**12):
                estado._cleanup_all()
            return await estado.get("a")
        self.assertIsNone(asyncio.run(probar()))


class PruebasRespuestaNoJson(unittest.IsolatedAsyncioTestCase):
    async def test_error_que_no_es_json(self):
        import orjson

        class Respuesta:
            status = 502
            request = None

            async def json(self):
                return orjson.loads("<html>")

            async def text(self):
                return "<html>Bad gateway</html>"
        with self.assertRaises(exceptions.UnknownError) as error:
            await checkAsyncException(Respuesta())
        self.assertIn("Bad gateway", str(error.exception))

    async def test_proxy_socks(self):
        req = nuevo()
        req.proxy = ProxyConfig("127.0.0.1", 9, ProxyType.SOCKS5)
        with self.assertRaises(exceptions.ConnectionFailed) as fallo:
            await req.make_async_request("GET", "/g/s/account", api="http://127.0.0.1:9")
        self.assertEqual(fallo.exception.reason, "proxy")


class PruebasPaginas(unittest.TestCase):
    def test_espera_entre_paginas_y_fin_sin_token(self):
        def por_token(size=25, pageToken=None):
            return Page([1, 2], "t2" if pageToken is None else None)
        por_token.__wrapped__ = None
        with mock.patch("zarpa.utils.pagination._by_token", return_value=True), \
             mock.patch("zarpa.utils.pagination.sleep_sync") as dormir:
            self.assertEqual(list(paginate_sync(por_token, size=2, delay=0.5)), [1, 2, 1, 2])
        dormir.assert_called_once_with(0.5)

    def test_espera_en_asincrono(self):
        async def miembros(start=0, size=25):
            return [start, start + 1] if start < 4 else []

        async def probar():
            with mock.patch("zarpa.utils.pagination.sleep") as dormir:
                dormir.side_effect = lambda s: asyncio.sleep(0)
                return [x async for x in paginate(miembros, size=2, delay=0.1)], dormir.call_count
        self.assertEqual(asyncio.run(probar()), ([0, 1, 2, 3], 2))


class PruebasEventos(unittest.TestCase):
    def test_evento_desconocido(self):
        manejador = MessageHandler()
        manejador.is_async = False
        vistos = []
        manejador.add_handler("unknown", vistos.append)
        manejador.call({"t": 99999, "o": {}})
        self.assertEqual(len(vistos), 1)

    def test_juntar_routers_con_middlewares(self):
        principal, otro = Router(), Router()
        principal.add_middleware(wsEvent.ANY, lambda e: None)
        otro.add_middleware(wsEvent.ANY, lambda e: None)
        principal.add_router(otro)
        self.assertEqual(len(principal.middlewares[wsEvent.ANY]), 2)

    def test_comando_sin_texto(self):
        llamadas = []
        evento = SimpleNamespace(message=SimpleNamespace(content=None))
        Router.command_validator(["!a"], llamadas.append)(evento)
        asyncio.run(AsyncRouter.command_validator(["!a"], llamadas.append)(evento))
        self.assertEqual(llamadas, [])

    def test_crear_un_evento_a_mano(self):
        class Sincrono(MessageHandler, SocketActions):
            pass
        vistos = []
        s = Sincrono()
        s.is_async = False
        s.add_handler(wsEvent.ANY, vistos.append)
        s.create_socket_event({"t": 1000, "o": {"chatMessage": {"type": 0, "content": "hola"}}})

        class Asincrono(AccionesAsync):
            async def call(self, datos):
                vistos.append(datos)
        asyncio.run(Asincrono().create_socket_event({"t": 1}))
        self.assertEqual(len(vistos), 2)
        self.assertIsInstance(vistos[0], Event)

    def test_lista_de_la_sala_con_miniatura(self):
        class Sala(SocketActions):
            def __init__(self):
                self.enviado = []
                self._id_gen = WSIdGenerator()

            def ws_send(self, *tipo, **datos):
                self.enviado.append(datos)
        sala = Sala()
        sala.set_screening_playlist("c1", 302, [("abc", "Vídeo", 60, "https://mini.jpg")])
        lista = io.StringIO(str(sala.enviado))
        self.assertIn("https://mini.jpg", lista.getvalue())


class PruebasUltimasRamas(unittest.TestCase):
    def test_comentario_dentro_de_un_texto(self):
        self.assertEqual(Generator.json_minify('{"a": "x/*y"}'), '{"a":"x/*y"}')

    def test_limite_cero(self):
        self.assertEqual(list(paginate_sync(lambda start=0, size=25: [1, 2], limit=0)), [])

    def test_la_ultima_pagina_llena_y_despues_nada(self):
        def miembros(start=0, size=25):
            return [start, start + 1] if start < 2 else []
        self.assertEqual(list(paginate_sync(miembros, size=2)), [0, 1])


class PruebasDiagnosticoDeVerdad(unittest.IsolatedAsyncioTestCase):
    """Las comprobaciones de python -m zarpa diagnostico, sin salir de este equipo."""

    def test_dns_del_sistema(self):
        from zarpa import __main__ as cli
        self.assertTrue(cli.resolver("localhost"))

    async def test_contesta(self):
        from tests.test_requester import ServidorLocal
        from zarpa import __main__ as cli
        async with ServidorLocal() as servidor:
            self.assertEqual(await asyncio.to_thread(cli.contesta, servidor.url + "/hola"), 200)
            self.assertEqual(await asyncio.to_thread(cli.contesta, servidor.url + "/error"), 400)

    def test_conexion_segura(self):
        from zarpa import __main__ as cli
        seguro = mock.MagicMock()
        seguro.__enter__.return_value.version.return_value = "TLSv1.3"
        contexto = mock.MagicMock()
        contexto.wrap_socket.return_value = seguro
        with mock.patch.object(cli.socket, "create_connection", return_value=mock.MagicMock()), \
             mock.patch.object(cli.ssl, "create_default_context", return_value=contexto):
            self.assertEqual(cli.tls("altamino.top"), "TLSv1.3")
        self.assertEqual(contexto.wrap_socket.call_args[1]["server_hostname"], "altamino.top")

    def falso_dns(self, respuesta):
        from zarpa import __main__ as cli

        def falso_socket(*a, **k):
            s = mock.MagicMock()
            s.__enter__.return_value = s

            def enviar(pregunta, destino):
                s.ident, s.pregunta = pregunta[:2], pregunta[12:]
            s.sendto.side_effect = enviar
            s.recvfrom.side_effect = lambda n: (respuesta(s.ident, s.pregunta), ("1.1.1.1", 53))
            return s
        return mock.patch.object(cli.socket, "socket", falso_socket)

    def test_dns_publico_con_nombre_sin_comprimir_y_respuesta_falsa(self):
        from zarpa import __main__ as cli
        #la respuesta repite el nombre entero en vez de apuntar a la pregunta
        with self.falso_dns(lambda ident, pregunta: ident + bytes.fromhex("81800001000100000000") + pregunta
                            + pregunta[:-4] + bytes.fromhex("000100010000003c000405060708")):
            self.assertEqual(cli.resolver_con("ejemplo.top", "1.1.1.1"), ["5.6.7.8"])
        #otro ID: no es la respuesta a esta pregunta
        with self.falso_dns(lambda ident, pregunta: b"\x00\x00" + bytes(10)), self.assertRaises(OSError):
            cli.resolver_con("ejemplo.top", "1.1.1.1")

    def test_como_programa(self):
        import contextlib
        import runpy
        import sys
        with mock.patch.object(sys, "argv", ["zarpa", "--help"]), contextlib.redirect_stdout(io.StringIO()) as salida, \
             self.assertRaises(SystemExit) as fin:
            runpy.run_module("zarpa", run_name="__main__")
        self.assertEqual(fin.exception.code, 0)
        self.assertIn("diagnostico", salida.getvalue())
