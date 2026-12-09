"""Cuando el servidor de AltAmino falla (páginas HTML 502/503) y cuando la sesión caduca."""

import asyncio
import unittest
from unittest import mock

from aiohttp import web

from tests.ayudantes import modulo
from zarpa import exceptions
from zarpa.api._async.auth import AuthModule
from zarpa.api._sync.auth import AuthModule as AuthModuleSincrono
from zarpa.clients._async.client import Client
from zarpa.clients.client import Client as ClienteSincrono
from zarpa.utils import requester as modulo_req
from zarpa.utils.requester import ContentTypeError, Requester

PAGINA_502 = "<html><body><h1>502 Bad Gateway</h1></body></html>"


class AltAminoInestable:
    """Un servidor local: /caido da páginas 502 las primeras veces; /cuenta dice que la sesión
    caducó si no llega el sid nuevo."""

    def __init__(self, fallos=1):
        self.fallos = fallos
        self.peticiones = []

    async def responder(self, request):
        self.peticiones.append((request.method, request.path, request.headers.get("NDCAUTH")))
        if request.path == "/caido":
            if self.fallos > 0:
                self.fallos -= 1
                return web.Response(text=PAGINA_502, status=502, content_type="text/html")
            return web.json_response({"api:statuscode": 0})
        if request.path == "/html":
            return web.Response(text=PAGINA_502, status=200, content_type="text/html")
        if request.headers.get("NDCAUTH") != "sid=NUEVO":
            return web.json_response({"api:statuscode": 105, "api:message": "Session is invalid."}, status=400)
        return web.json_response({"api:statuscode": 0, "ok": True})

    async def __aenter__(self):
        app = web.Application()
        app.router.add_route("*", "/{camino:.*}", self.responder)
        self.runner = web.AppRunner(app)
        await self.runner.setup()
        sitio = web.TCPSite(self.runner, "127.0.0.1", 0)
        await sitio.start()
        self.url = f"http://127.0.0.1:{sitio._server.sockets[0].getsockname()[1]}"
        return self

    async def __aexit__(self, *error):
        await self.runner.cleanup()


def nuevo(sid="VIEJO"):
    req = Requester("zarpa-pruebas", "19" + "0" * 80, "es", "es-ES")
    req.limiter.enabled = False
    req.sid = sid
    return req


class PruebasServidorCaido(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        for nombre in ("asleep", "sleep"):
            parche = mock.patch.object(modulo_req, nombre, new=mock.AsyncMock() if nombre == "asleep" else mock.Mock())
            parche.start()
            self.addCleanup(parche.stop)

    async def test_un_get_se_repite_tras_un_502(self):
        async with AltAminoInestable(fallos=2) as servidor:
            respuesta = await nuevo().make_async_request("GET", "/caido", api=servidor.url)
            self.assertEqual(respuesta.status, 200)
            self.assertEqual(len(servidor.peticiones), 3)

    async def test_si_sigue_caido_da_un_error_claro_con_el_estado(self):
        async with AltAminoInestable(fallos=10) as servidor:
            with self.assertRaises(exceptions.InvalidResponse) as error:
                await nuevo().make_async_request("GET", "/caido", api=servidor.url)
            self.assertEqual(error.exception.status, 502)
            self.assertIn("instead of JSON (HTTP 502)", str(error.exception))
            self.assertEqual(len(servidor.peticiones), 1 + modulo_req.SERVER_RETRIES)
            #un POST no se repite: podría hacerse dos veces
            with self.assertRaises(ContentTypeError):
                await nuevo().make_async_request("POST", "/caido", {}, api=servidor.url)
            self.assertEqual(len(servidor.peticiones), 2 + modulo_req.SERVER_RETRIES)

    async def test_una_pagina_html_con_200_tambien_es_invalid_response(self):
        async with AltAminoInestable() as servidor:
            respuesta = await nuevo().make_async_request("GET", "/html", api=servidor.url)
            with self.assertRaises(exceptions.InvalidResponse) as error:
                await respuesta.json()
            self.assertEqual(error.exception.status, 200)

    async def test_sincrona(self):
        async with AltAminoInestable(fallos=1) as servidor:
            def pedir():
                req = nuevo()
                ok = req.make_request("GET", "/caido", api=servidor.url)
                servidor.fallos = 10
                with self.assertRaises(exceptions.InvalidResponse):
                    req.make_request("GET", "/caido", api=servidor.url)
                return ok
            self.assertEqual((await asyncio.to_thread(pedir)).status, 200)
            self.assertEqual(len(servidor.peticiones), 2 + 1 + modulo_req.SERVER_RETRIES)


class PruebasRenovarSesion(unittest.IsolatedAsyncioTestCase):
    def renovador(self, req, sid="NUEVO", resultado=True):
        async def renovar():
            await asyncio.sleep(0.01)
            req.sid = sid
            return resultado
        return mock.AsyncMock(side_effect=renovar)

    async def test_renueva_una_sola_vez_aunque_caduquen_varias_a_la_vez(self):
        async with AltAminoInestable() as servidor:
            req = nuevo()
            req.session_renewer = self.renovador(req)
            respuestas = await asyncio.gather(*(req.make_async_request("GET", "/cuenta", api=servidor.url)
                                                for _ in range(5)))
            self.assertTrue(all(r.status == 200 for r in respuestas))
            req.session_renewer.assert_awaited_once()

    async def test_sin_renovador_o_si_no_puede_se_ve_el_error_original(self):
        async with AltAminoInestable() as servidor:
            with self.assertRaises(exceptions.InvalidSession):
                await nuevo().make_async_request("GET", "/cuenta", api=servidor.url)
            req = nuevo()
            req.session_renewer = mock.AsyncMock(side_effect=exceptions.TooManyRequests("espera"))
            with mock.patch.object(modulo_req.log, "warning") as aviso:
                with self.assertRaises(exceptions.InvalidSession):
                    await req.make_async_request("GET", "/cuenta", api=servidor.url)
            aviso.assert_called_once()
            #si renovar no cambia nada, no se repite sin fin
            req = nuevo()
            req.session_renewer = self.renovador(req, sid="OTRO")
            with self.assertRaises(exceptions.InvalidSession):
                await req.make_async_request("GET", "/cuenta", api=servidor.url)
            req.session_renewer.assert_awaited_once()

    async def test_no_renueva_al_iniciar_o_cerrar_sesion(self):
        async with AltAminoInestable() as servidor:
            req = nuevo()
            req.session_renewer = self.renovador(req)
            with self.assertRaises(exceptions.InvalidSession):
                await req.make_async_request("POST", "/g/s/auth/login", {}, api=servidor.url)
            req.session_renewer.assert_not_awaited()

    async def test_sincrona(self):
        async with AltAminoInestable() as servidor:
            def pedir():
                req = nuevo()
                renovar = mock.Mock(side_effect=lambda: setattr(req, "sid", "NUEVO") or True)
                req.session_renewer = renovar
                ok = req.make_request("GET", "/cuenta", api=servidor.url)
                #otra petición que salió con el sid viejo ya no vuelve a entrar
                self.assertTrue(req._renew("VIEJO"))
                sin = nuevo()
                with self.assertRaises(exceptions.InvalidSession):
                    sin.make_request("GET", "/cuenta", api=servidor.url)
                falla = nuevo()
                falla.session_renewer = mock.Mock(side_effect=exceptions.TooManyRequests("espera"))
                with mock.patch.object(modulo_req.log, "warning"), self.assertRaises(exceptions.InvalidSession):
                    falla.make_request("GET", "/cuenta", api=servidor.url)
                return ok, renovar
            ok, renovar = await asyncio.to_thread(pedir)
            self.assertEqual(ok.status, 200)
            renovar.assert_called_once()


class PruebasAuth(unittest.IsolatedAsyncioTestCase):
    async def test_login_recuerda_los_datos_y_renovar_vuelve_a_entrar_y_reconecta(self):
        auth = modulo(AuthModule, {"sid": "S", "auid": "u1"})
        auth.req.deviceId = "19" + "0" * 80
        auth.ws_connect = mock.AsyncMock()
        auth.ws_disconnect = mock.AsyncMock()
        self.assertFalse(await auth._renew_session())
        await auth.login("bot@ejemplo.com", "clave")
        self.assertEqual(auth._login_data, ("bot@ejemplo.com", "clave", None, 100))
        auth.login = mock.AsyncMock()
        auth.reconnect = mock.AsyncMock()
        with mock.patch("zarpa.api._async.auth.log.warning"):
            self.assertTrue(await auth._renew_session())
        auth.login.assert_awaited_once_with("bot@ejemplo.com", "clave", None, 100)
        auth.reconnect.assert_awaited_once()
        await auth.logout()
        self.assertIsNone(auth._login_data)

    def test_sincrono(self):
        auth = modulo(AuthModuleSincrono, {"sid": "S", "auid": "u1"})
        self.assertFalse(auth._renew_session())
        auth._login_data = ("bot@ejemplo.com", None, "secreto", 100)
        auth.login = mock.Mock()
        auth.reconnect = mock.Mock()
        with mock.patch("zarpa.api._sync.auth.log.warning"):
            self.assertTrue(auth._renew_session())
        auth.login.assert_called_once_with("bot@ejemplo.com", None, "secreto", 100)

    def test_los_clientes_renuevan_salvo_que_se_pida_lo_contrario(self):
        for clase in (Client, ClienteSincrono):
            con = clase(deviceId="19" + "0" * 80, socket_enable=False)
            self.assertEqual(con.req.session_renewer, con._renew_session)
            sin = clase(deviceId="19" + "0" * 80, socket_enable=False, renew_session=False)
            self.assertIsNone(sin.req.session_renewer)

    def test_reconnect_sincrono_cierra_y_vuelve_a_abrir(self):
        cliente = ClienteSincrono(deviceId="19" + "0" * 80, socket_enable=False)
        cliente.socket = object()
        cliente.ws_disconnect = mock.Mock()
        cliente.ws_connect = mock.Mock()
        with mock.patch("zarpa.ws.socket.sleep"):
            cliente.reconnect()
        cliente.ws_disconnect.assert_called_once()
        cliente.ws_connect.assert_called_once()
        self.assertIsNone(cliente.socket)
        cliente.socket = None
        cliente.reconnect()
        self.assertEqual(cliente.ws_connect.call_count, 2)


if __name__ == "__main__":
    unittest.main()
