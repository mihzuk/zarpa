"""Los secretos no salen en el registro, los fallos de red dicen qué pasó y el diagnóstico."""

import asyncio
import contextlib
import io
import logging
import socket
import ssl
import unittest
from unittest import mock

import aiohttp
import httpx

from tests.test_requester import ServidorLocal, nuevo
from zarpa import __main__ as cli
from zarpa import exceptions
from zarpa.objects.args import ProxyConfig, ProxyType
from zarpa.utils import log
from zarpa.utils.network import connection_failed, reason_of
from zarpa.utils.redact import redact_body, redact_headers, redact_url

CONTRASENA = "contrasena-secreta-123"
SID = "sid-secreto-abc"


class CapturarRegistro:
    """Lo que zarpa escribe en el registro mientras dura el bloque, en DEBUG."""

    def __enter__(self):
        #el Logger de zarpa escribe directamente en su manejador de consola
        self.texto = io.StringIO()
        self.cambio = mock.patch.object(log, "console_handler", logging.StreamHandler(self.texto))
        self.cambio.start()
        self.nivel = log.logger.level
        log.logger.setLevel(logging.DEBUG)
        return self

    def __exit__(self, *error):
        self.cambio.stop()
        log.logger.setLevel(self.nivel)

    @property
    def valor(self):
        return self.texto.getvalue()


class PruebasTachar(unittest.TestCase):
    def test_cabeceras(self):
        tachadas = redact_headers({"NDCAUTH": f"sid={SID}", "Proxy-Authorization": "Basic x", "AUID": "u1"})
        self.assertEqual(tachadas, {"NDCAUTH": "sid=***", "Proxy-Authorization": "***", "AUID": "u1"})

    def test_cuerpo(self):
        cuerpo = {"email": "a@b.c", "secret": f"0 {CONTRASENA}", "v": 2, "extra": {"sid": SID, "lista": [{"code": "1234"}]}}
        tachado = redact_body(cuerpo)
        self.assertEqual(tachado["secret"], "***")
        self.assertEqual(tachado["extra"]["sid"], "***")
        self.assertEqual(tachado["extra"]["lista"][0]["code"], "***")
        self.assertEqual((tachado["email"], tachado["v"]), ("a@b.c", 2))
        self.assertEqual(cuerpo["secret"], f"0 {CONTRASENA}")  #el cuerpo de verdad no se toca
        self.assertEqual(redact_body(b"12345"), "<5 bytes>")
        self.assertIsNone(redact_body(None))

    def test_url_del_proxy(self):
        self.assertEqual(redact_url("http://yo:clave@1.2.3.4:8080"), "http://***@1.2.3.4:8080")
        self.assertEqual(redact_url("socks5://1.2.3.4:1080"), "socks5://1.2.3.4:1080")
        self.assertEqual(redact_url(None), "No proxy")


class PruebasRegistroDePeticiones(unittest.IsolatedAsyncioTestCase):
    async def test_ni_contrasena_ni_sid_en_el_registro(self):
        async with ServidorLocal() as servidor:
            req = nuevo()
            req.sid = SID
            with CapturarRegistro() as registro:
                await req.make_async_request("POST", "/g/s/auth/login", {"email": "a@b.c", "secret": f"0 {CONTRASENA}"}, api=servidor.url)
                await asyncio.to_thread(req.make_request, "POST", "/g/s/auth/login", {"secret": f"0 {CONTRASENA}"}, api=servidor.url)
            #la petición sí llevó la sesión y la contraseña; el registro no
            self.assertIn(SID, servidor.peticiones[0][2]["NDCAUTH"])
            self.assertIn(CONTRASENA.encode(), servidor.peticiones[0][3])
            self.assertIn("/g/s/auth/login", registro.valor)
            self.assertNotIn(CONTRASENA, registro.valor)
            self.assertNotIn(SID, registro.valor)
            self.assertIn("sid=***", registro.valor)

    async def test_ni_la_clave_del_proxy(self):
        proxy = ProxyConfig("127.0.0.1", 9, ProxyType.HTTP, "yo", "clave-del-proxy")
        req = nuevo()
        req.proxy = proxy
        with CapturarRegistro() as registro, self.assertRaises(exceptions.ConnectionFailed):
            await req.make_async_request("GET", "/g/s/account", api="http://127.0.0.1:9")
        self.assertNotIn("clave-del-proxy", registro.valor)


class PruebasFallosDeRed(unittest.IsolatedAsyncioTestCase):
    def test_motivos(self):
        dns = httpx.ConnectError("[Errno 11001] getaddrinfo failed")
        self.assertEqual(reason_of(dns), "dns")
        envuelto = httpx.ConnectError("fallo")
        envuelto.__cause__ = socket.gaierror(-2, "Name or service not known")
        self.assertEqual(reason_of(envuelto), "dns")
        self.assertEqual(reason_of(httpx.ConnectTimeout("lento")), "timeout")
        self.assertEqual(reason_of(asyncio.TimeoutError()), "timeout")
        self.assertEqual(reason_of(ssl.SSLError("certificado")), "tls")
        self.assertEqual(reason_of(httpx.ProxyError("proxy")), "proxy")
        self.assertEqual(reason_of(ConnectionRefusedError("rechazada")), "connection")

    def test_el_error_dice_que_hacer(self):
        error = connection_failed(socket.gaierror(11001, "getaddrinfo failed"), "https://dev-service.altamino.top/api/v1/g/s/account")
        self.assertIsInstance(error, exceptions.ConnectionFailed)
        self.assertIsInstance(error, ConnectionError)  #quien capturaba OSError lo sigue capturando
        self.assertIsInstance(error, exceptions.LibraryError)
        self.assertEqual((error.host, error.reason), ("dev-service.altamino.top", "dns"))
        self.assertIn("1.1.1.1", str(error))
        self.assertIn("python -m zarpa diagnostico", str(error))

    async def test_peticion_a_un_servidor_que_no_existe(self):
        #.invalid no existe nunca (RFC 2606): el DNS siempre falla
        req = nuevo()
        with self.assertRaises(exceptions.ConnectionFailed) as asincrono:
            await req.make_async_request("GET", "/g/s/account", api="http://zarpa-pruebas.invalid")
        self.assertEqual(asincrono.exception.reason, "dns")
        self.assertIsInstance(asincrono.exception.__cause__, aiohttp.ClientError)
        with self.assertRaises(exceptions.ConnectionFailed) as sincrono:
            await asyncio.to_thread(req.make_request, "GET", "/g/s/account", api="http://zarpa-pruebas.invalid")
        self.assertEqual((sincrono.exception.reason, sincrono.exception.host), ("dns", "zarpa-pruebas.invalid"))

    async def test_conexion_rechazada(self):
        req = nuevo()
        with self.assertRaises(exceptions.ConnectionFailed) as fallo:
            await req.make_async_request("GET", "/g/s/account", api="http://127.0.0.1:9")
        self.assertEqual(fallo.exception.reason, "connection")

    async def test_los_errores_de_altamino_no_se_tocan(self):
        async with ServidorLocal() as servidor:
            with self.assertRaises(exceptions.AminoError):
                await nuevo().make_async_request("GET", "/x/error", api=servidor.url)


class PruebasDiagnostico(unittest.TestCase):
    def ejecutar(self, **cambios):
        lineas = []
        with mock.patch.multiple(cli, **cambios):
            fallos = cli.diagnostico(lineas.append)
        return fallos, "\n".join(lineas)

    def test_todo_bien(self):
        fallos, texto = self.ejecutar(resolver=lambda h: ["104.21.13.149"], tls=lambda h: "TLSv1.3", contesta=lambda u: 400)
        self.assertEqual(fallos, 0)
        self.assertIn("Todo bien", texto)
        self.assertEqual(texto.count("[OK]"), 6)

    def test_el_dns_de_la_red_falla_y_el_publico_no(self):
        def sin_dns(host):
            raise socket.gaierror(11001, "getaddrinfo failed")
        fallos, texto = self.ejecutar(resolver=sin_dns, resolver_con=lambda h, s: ["104.21.13.149"],
                                      tls=lambda h: "TLSv1.3", contesta=lambda u: 400)
        self.assertEqual(fallos, 2)  #el DNS de los dos servidores
        self.assertIn("[FALLA] DNS de dev-service.altamino.top", texto)
        self.assertIn("[OK]    DNS público 1.1.1.1", texto)
        self.assertIn("one.one.one.one", texto)
        self.assertNotIn("Conexión segura", texto)  #sin DNS no se intenta

    def test_sale_con_1_si_algo_falla(self):
        with mock.patch.object(cli, "diagnostico", return_value=2):
            self.assertEqual(cli.main(["diagnostico"]), 1)
        with mock.patch.object(cli, "diagnostico", return_value=0):
            self.assertEqual(cli.main(["diagnostico"]), 0)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            cli.main([])

    def test_pregunta_a_un_dns_publico(self):
        #una respuesta de DNS de verdad (A de ejemplo.top -> 1.2.3.4), con el ID de la pregunta
        def falso_socket(*a, **k):
            s = mock.MagicMock()
            s.__enter__.return_value = s
            def enviar(pregunta, destino):
                s.ident = pregunta[:2]
                s.pregunta = pregunta[12:]
            s.sendto.side_effect = enviar
            s.recvfrom.side_effect = lambda n: (s.ident + bytes.fromhex("81800001000100000000") + s.pregunta
                                               + bytes.fromhex("c00c000100010000003c000401020304"), ("1.1.1.1", 53))
            return s
        with mock.patch.object(cli.socket, "socket", falso_socket):
            self.assertEqual(cli.resolver_con("ejemplo.top", "1.1.1.1"), ["1.2.3.4"])
