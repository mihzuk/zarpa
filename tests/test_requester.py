"""Las peticiones HTTP de verdad, contra un servidor local: cabeceras, firma, errores y respuestas."""

import asyncio
import json
import unittest
from unittest import mock

from aiohttp import web

from zarpa import exceptions
from zarpa.objects.args import ProxyConfig, ProxyPool, ProxyUsage
from zarpa.utils import requester as modulo
from zarpa.utils.requester import ContentTypeError, Requester, resolve_proxy


class ServidorLocal:
    """Un AltAmino de mentira: apunta cada petición y contesta según la ruta."""

    def __init__(self):
        self.peticiones = []

    async def responder(self, request):
        cuerpo = await request.read()
        self.peticiones.append((request.method, request.path_qs, dict(request.headers), cuerpo))
        ruta = request.path
        if ruta.endswith("/error"):
            return web.json_response({"api:statuscode": 107, "api:message": "No existe."}, status=400)
        if ruta.endswith("/vacio"):
            return web.Response(body=b"  ", content_type="application/json")
        if ruta.endswith("/texto"):
            return web.Response(text="hola", content_type="text/plain")
        if ruta.endswith("/creado"):
            return web.json_response({"api:statuscode": 0}, status=201)
        return web.json_response({"api:statuscode": 0, "ruta": ruta})

    async def __aenter__(self):
        app = web.Application()
        app.router.add_route("*", "/{camino:.*}", self.responder)
        self.runner = web.AppRunner(app)
        await self.runner.setup()
        sitio = web.TCPSite(self.runner, "127.0.0.1", 0)
        await sitio.start()
        puerto = sitio._server.sockets[0].getsockname()[1]
        self.url = f"http://127.0.0.1:{puerto}"
        return self

    async def __aexit__(self, *error):
        await self.runner.cleanup()


def nuevo():
    req = Requester("zarpa-pruebas", "19" + "0" * 80, "es", "es-ES")
    req.limiter.enabled = False
    return req


class PruebasPeticiones(unittest.IsolatedAsyncioTestCase):
    async def test_asincrona_con_cabeceras_y_firma(self):
        async with ServidorLocal() as servidor:
            req = nuevo()
            req.sid, req.userId = "SID", "yo"
            with mock.patch.object(modulo, "api_url", servidor.url):
                respuesta = await req.make_async_request("POST", "/x302/s/blog", {"title": "t"}, headers={"X-Extra": "1"})
                datos = await respuesta.json()
            metodo, ruta, cabeceras, cuerpo = servidor.peticiones[0]
            self.assertEqual((metodo, ruta, datos["ruta"]), ("POST", "/x302/s/blog", "/x302/s/blog"))
            self.assertEqual((cabeceras["NDCAUTH"], cabeceras["AUID"], cabeceras["X-Extra"]), ("sid=SID", "yo", "1"))
            self.assertIn("NDC-MSG-SIG", cabeceras)
            enviado = json.loads(cuerpo)
            self.assertEqual(enviado["title"], "t")
            self.assertIn("timestamp", enviado)
            self.assertEqual((respuesta.status, respuesta.method), (200, "POST"))
            self.assertEqual(respuesta.request.headers["NDCAUTH"], "sid=SID")
            self.assertTrue((await respuesta.text()).startswith("{"))
            self.assertTrue((await respuesta.get_bytes()).startswith(b"{"))

    async def test_asincrona_errores_y_respuestas_raras(self):
        async with ServidorLocal() as servidor:
            req = nuevo()
            with self.assertRaises(exceptions.UnexistentData) as error:
                await req.make_async_request("GET", "/error", api=servidor.url)
            self.assertEqual(error.exception.code, 107)
            creado = await req.make_async_request("POST", "/creado", b"bytes", allowed_code=[200, 201], api=servidor.url)
            self.assertEqual(creado.status, 201)
            self.assertIsNone(await (await req.make_async_request("GET", "/vacio", api=servidor.url)).json())
            texto = await req.make_async_request("GET", "/texto", api=servidor.url)
            with self.assertRaises(ContentTypeError):
                await texto.json()
            self.assertEqual(await texto.text(), "hola")
            sin_sid = servidor.peticiones[0][2]
            self.assertNotIn("NDCAUTH", sin_sid)
            self.assertEqual(servidor.peticiones[1][3], b"bytes")

    async def test_sincrona(self):
        async with ServidorLocal() as servidor:
            req = nuevo()
            req.sid = "SID"

            def pedir():
                with mock.patch.object(modulo, "api_url", servidor.url):
                    ok = req.make_request("POST", "/x302/s/blog", {"title": "t"})
                    with self.assertRaises(exceptions.UnexistentData):
                        req.make_request("GET", "/error")
                    vacio = req.make_request("GET", "/vacio")
                    texto = req.make_request("GET", "/texto")
                    creado = req.make_request("POST", "/creado", b"bytes", allowed_code=201)
                return ok, vacio, texto, creado

            ok, vacio, texto, creado = await asyncio.to_thread(pedir)
            self.assertEqual(ok.json()["ruta"], "/x302/s/blog")
            self.assertTrue(ok.text().startswith("{"))
            self.assertTrue(ok.get_bytes().startswith(b"{"))
            self.assertIsNone(vacio.json())
            with self.assertRaises(ContentTypeError):
                texto.json()
            self.assertEqual(texto.text(), "hola")
            self.assertEqual(creado.status, 201)
            self.assertEqual(servidor.peticiones[0][2]["NDCAUTH"], "sid=SID")
            self.assertIn("timestamp", json.loads(servidor.peticiones[0][3]))

    async def test_el_limite_se_aplica_sin_api_propia(self):
        async with ServidorLocal() as servidor:
            req = nuevo()
            req.limiter.wait_async = mock.AsyncMock()
            with mock.patch.object(modulo, "api_url", servidor.url):
                await req.make_async_request("POST", "/x302/s/chat/thread/c1/message", {})
                await req.make_async_request("GET", "/otra", api=servidor.url)
            req.limiter.wait_async.assert_awaited_once_with("POST", "/x302/s/chat/thread/c1/message")


class PruebasConexionCompartida(unittest.IsolatedAsyncioTestCase):
    async def test_asincrona_reutiliza_la_sesion_y_close_la_cierra(self):
        async with ServidorLocal() as servidor:
            req = nuevo()
            await req.make_async_request("GET", "/a", api=servidor.url)
            sesion = req._session
            await req.make_async_request("GET", "/b", api=servidor.url)
            self.assertIs(req._session, sesion)
            await req.close_async()
            self.assertTrue(sesion.closed)
            self.assertIsNone(req._session)
            #tras cerrarla, la siguiente abre otra
            await req.make_async_request("GET", "/c", api=servidor.url)
            self.assertIsNot(req._session, sesion)
            await req.close_async()
            await req.close_async()

    async def test_sincrona_reutiliza_el_cliente_y_close_lo_cierra(self):
        async with ServidorLocal() as servidor:
            def pedir():
                req = nuevo()
                req.make_request("GET", "/a", api=servidor.url)
                cliente = req._client
                req.make_request("GET", "/b", api=servidor.url)
                self.assertIs(req._client, cliente)
                req.close()
                self.assertTrue(cliente.is_closed)
                req.close()
            await asyncio.to_thread(pedir)

    async def test_los_clientes_cierran_websocket_y_http(self):
        from zarpa.clients._async.client import Client
        from zarpa.clients.client import Client as ClienteSincrono
        cliente = Client(deviceId="19" + "0" * 80, socket_enable=False)
        cliente.req.close_async = mock.AsyncMock()
        await cliente.close()
        cliente.req.close_async.assert_awaited_once()
        sincrono = ClienteSincrono(deviceId="19" + "0" * 80, socket_enable=False)
        sincrono.req.close = mock.Mock()
        sincrono.close()
        sincrono.req.close.assert_called_once()


class PruebasProxy(unittest.TestCase):
    def test_elegir_proxy(self):
        uno = ProxyConfig.from_url("http://127.0.0.1:8080")
        self.assertIs(resolve_proxy(uno), uno)
        self.assertIsNone(resolve_proxy(None))
        grupo = ProxyPool([uno])
        self.assertIs(resolve_proxy(grupo, ProxyUsage.HTTP), uno)


if __name__ == "__main__":
    unittest.main()
