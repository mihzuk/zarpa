"""El websocket de principio a fin: el asíncrono contra un servidor websocket local de verdad (se
conecta, firma, recibe eventos, hace ping y se cierra) y cada caso raro de los dos websockets."""

import asyncio
import logging
import threading
import unittest
from types import SimpleNamespace
from unittest import mock

import websocket
from aiohttp import WSMsgType, web

from tests.test_reconexion import ConexionFalsa, SocketFalso
from zarpa.objects.args import ProxyConfig, ProxyType, wsEvent
from zarpa.ws import socket as modulo_sincrono
from zarpa.ws._async import socket as modulo
from zarpa.ws.socket import Socket as SocketSincrono


def setUpModule():
    logging.disable(logging.CRITICAL)  #los fallos de estas pruebas son a propósito


def tearDownModule():
    logging.disable(logging.NOTSET)


class ServidorWebsocket:
    """Un websocket de AltAmino de mentira: manda un evento, algo que no es JSON y apunta lo que recibe."""

    def __init__(self):
        self.cabeceras = None
        self.ruta = None
        self.recibido = []

    async def atender(self, request):
        self.cabeceras, self.ruta = dict(request.headers), request.path_qs
        ws = web.WebSocketResponse()
        await ws.prepare(request)
        await ws.send_str("esto no es JSON")
        await ws.send_str('{"t": 1000, "o": {"chatMessage": {"type": 0, "content": "hola"}, "ndcId": 302}}')
        async for mensaje in ws:
            if mensaje.type == WSMsgType.TEXT:
                self.recibido.append(mensaje.json())
        return ws

    async def __aenter__(self):
        app = web.Application()
        app.router.add_get("/", self.atender)
        self.runner = web.AppRunner(app)
        await self.runner.setup()
        sitio = web.TCPSite(self.runner, "127.0.0.1", 0)
        await sitio.start()
        self.url = f"http://127.0.0.1:{sitio._server.sockets[0].getsockname()[1]}"
        return self

    async def __aexit__(self, *error):
        await self.runner.cleanup()


def socket_async():
    ws = SocketFalso()
    ws.is_async = True
    ws.get_community_client = lambda comId=None: SimpleNamespace(comId=comId)
    return ws


async def esperar(condicion, segundos=10):
    for _ in range(int(segundos * 100)):
        if condicion():
            return
        await asyncio.sleep(0.01)
    raise AssertionError("no llegó a pasar")


class Lector(ConexionFalsa):
    """Una conexión cuyo receive lanza lo que se le diga (también CancelledError)."""

    async def receive(self):
        raise self.mensajes.pop(0)


class PruebasConexionDeVerdad(unittest.IsolatedAsyncioTestCase):
    async def test_conecta_recibe_y_hace_ping(self):
        async with ServidorWebsocket() as servidor:
            ws = socket_async()
            eventos = []

            async def apuntar(evento):
                eventos.append(evento)
            ws.add_handler(wsEvent.on_text_message, apuntar)
            with mock.patch.object(modulo, "ws_url", servidor.url), mock.patch.object(modulo, "ws_ping_time", 0.05):
                await ws.ws_connect()
                await ws.ws_connect()  #ya está en marcha: no abre otra
                await esperar(lambda: eventos and servidor.recibido)
                await ws.ws_shutdown()
            self.assertEqual(eventos[0].message.content, "hola")
            self.assertEqual(servidor.recibido[0]["t"], 116)  #el ping de AltAmino
            self.assertEqual(servidor.cabeceras["NDCAUTH"], "sid=sid")
            self.assertTrue(servidor.cabeceras["NDC-MSG-SIG"])
            self.assertTrue(servidor.ruta.startswith("/?signbody=dispositivo%7C"))
            self.assertIsNone(ws.connection)

    async def test_con_proxy_que_no_contesta(self):
        for tipo in (ProxyType.HTTP, ProxyType.SOCKS5):
            ws = socket_async()
            ws.proxy = ProxyConfig("127.0.0.1", 9, tipo)
            with self.assertRaises(Exception):
                await ws._open_connection()
            await ws._teardown_session()
            self.assertIsNone(ws.ws_client_session)


class PruebasCasosRaros(unittest.IsolatedAsyncioTestCase):
    async def test_socket_wait(self):
        ws = socket_async()
        esperas = []

        async def dormir(s):
            esperas.append(s)
            ws.socket_enable = False
        with mock.patch.object(modulo, "asleep", dormir):
            await ws.socket_wait()
        self.assertEqual(esperas, [3])

        ws = socket_async()
        tarea = asyncio.create_task(ws.socket_wait())
        await asyncio.sleep(0)
        tarea.cancel()
        await tarea  #cancelado: se desconecta y termina sin error
        self.assertIsNone(ws.connection)

    async def test_supervisor_cancelado_mientras_conecta(self):
        ws = socket_async()

        async def abrir():
            raise asyncio.CancelledError
        ws._open_connection = abrir
        await ws._supervisor()  #termina sin propagar la cancelación

    async def test_supervisor_espera_mientras_hay_conexion(self):
        ws = socket_async()
        ws.connection = ConexionFalsa()
        vueltas = []

        async def dormir(s):
            vueltas.append(s)
            if len(vueltas) == 2:
                ws.socket_enable = False
        with mock.patch.object(modulo, "asleep", dormir):
            await ws._supervisor()
        self.assertEqual(vueltas, [2, 2])

    async def test_lector(self):
        ws = socket_async()
        await ws.ws_resolve()  #sin conexión no hace nada
        for error, sigue in ((asyncio.TimeoutError(), None), (ValueError("raro"), None)):
            ws.connection = Lector([error])
            await ws.ws_resolve()
            self.assertIs(ws.connection, sigue)
        conexion = Lector([asyncio.CancelledError()])
        ws.connection = conexion
        await ws.ws_resolve()  #cancelado: la deja como está
        self.assertIs(ws.connection, conexion)

    async def test_lector_cancelado_en_un_manejador(self):
        ws = socket_async()

        async def cancelar(datos):
            raise asyncio.CancelledError
        ws.call = cancelar
        conexion = ConexionFalsa([SimpleNamespace(type=WSMsgType.TEXT, data='{"t": 1}')])
        ws.connection = conexion
        await ws.ws_resolve()
        self.assertIs(ws.connection, conexion)

    async def test_ping(self):
        ws = socket_async()
        fallos = []

        async def enviar(*a, **k):
            fallos.append(1)
            if len(fallos) == 1:
                raise ValueError("no se pudo")
            ws.socket_enable = False
        ws.ws_send = enviar
        ws.connection = ConexionFalsa()
        with mock.patch.object(modulo, "asleep", lambda s: asyncio.sleep(0)):
            await ws._Socket__pinger()
        self.assertEqual(len(fallos), 2)

        async def cancelar(*a, **k):
            raise asyncio.CancelledError
        ws.socket_enable, ws.ws_send = True, cancelar
        await ws._Socket__pinger()  #cancelado: termina sin error

    async def test_enviar(self):
        ws = socket_async()
        await ws.ws_send(116)  #sin conexión no hace nada

        class Cancelada(ConexionFalsa):
            async def send_json(self, datos):
                raise asyncio.CancelledError
        ws.connection = Cancelada()
        with self.assertRaises(asyncio.CancelledError):
            await ws.ws_send(116)

    async def test_cerrar_lo_que_falla_al_cerrarse(self):
        ws = socket_async()
        tarea = asyncio.create_task(asyncio.sleep(10))
        ws.task_receiver = tarea

        class NoCierra(ConexionFalsa):
            async def close(self):
                raise OSError("ya cerrada")

        class SesionRota:
            async def close(self):
                raise OSError("ya cerrada")
        ws.connection, ws.ws_client_session = NoCierra(), SesionRota()
        await ws.ws_disconnect()
        await asyncio.sleep(0)
        self.assertTrue(tarea.cancelled())
        self.assertEqual((ws.task_receiver, ws.connection, ws.ws_client_session), (None, None, None))


class SocketSincronoFalso(SocketSincrono):
    def __init__(self):
        super().__init__()
        self.socket_enable = True
        self.deviceId = "dispositivo"
        self.userId = "yo"
        self.sid = "sid"
        self.language = "es"
        self.is_async = False


class PruebasSocketSincrono(unittest.TestCase):
    def test_conectar(self):
        ws = SocketSincronoFalso()
        hilos = []
        with mock.patch.object(modulo_sincrono, "Thread", lambda target, daemon=None: SimpleNamespace(start=lambda: hilos.append(target))), \
             mock.patch.object(modulo_sincrono.websocket, "WebSocketApp") as app:
            ws.ws_connect()
            ws.ws_connect()  #ya hay socket: no abre otro
        self.assertEqual(app.call_count, 1)
        url, opciones = app.call_args[0][0], app.call_args[1]
        self.assertTrue(url.endswith("/?signbody=" + url.split("signbody=")[1]))
        self.assertEqual(opciones["header"]["NDCAUTH"], "sid=sid")
        self.assertEqual([h.__name__ for h in hilos], ["ws_run_forever", "reconnect_handler", "ping_handler"])
        self.assertTrue(ws.active)

    def test_sin_sesion_apagado_o_con_error(self):
        ws = SocketSincronoFalso()
        ws.socket_enable = False
        ws.ws_connect()
        ws.socket_enable, ws.sid = True, None
        ws._run_altamino_socket()
        self.assertIsNone(ws.socket)
        ws.sid = "sid"
        with mock.patch.object(modulo_sincrono.websocket, "WebSocketApp", side_effect=RuntimeError("roto")):
            ws._run_altamino_socket()  #el error se registra, no sale
        self.assertIsNone(ws.socket)

    def test_ping_y_reconexion(self):
        ws = SocketSincronoFalso()
        ws.socket, ws.active = mock.MagicMock(), True
        pasos = []

        def dormir(s):
            pasos.append(s)
            if len(pasos) >= 2:
                ws.socket = None
        with mock.patch.object(modulo_sincrono, "sleep", dormir):
            ws.ping_handler()
        self.assertEqual(len(pasos), 2)

        ws.socket, ws.active = mock.MagicMock(), True
        ws.ws_disconnect = mock.MagicMock(side_effect=lambda: setattr(ws, "active", False))
        ws.ws_connect = mock.MagicMock()
        with mock.patch.object(modulo_sincrono, "sleep", lambda s: None):
            ws.reconnect_handler()
        ws.ws_disconnect.assert_called_once()
        ws.ws_connect.assert_called_once()

    def test_correr_mensajes_y_enviar(self):
        ws = SocketSincronoFalso()
        ws.ws_run_forever()  #sin socket no hace nada
        ws.ws_send(116)  #sin socket no hace nada
        ws.socket, ws.active = mock.MagicMock(), True
        ws.ws_run_forever()
        ws.socket.run_forever.assert_called_once()
        ws.ws_send(116, o={})
        ws.socket.send.assert_called_once()
        ws.socket.send.side_effect = websocket._exceptions.WebSocketConnectionClosedException()
        ws.ws_send(116)  #cerrado: se registra y sigue

        vistos = []
        ws.add_handler(wsEvent.ANY, vistos.append)
        ws.handle_message(None, '{"t": 1000, "o": {"chatMessage": {"type": 0, "content": "hola"}}}')
        ws.handle_message(None, "esto no es JSON")
        self.assertEqual(len(vistos), 1)

    def test_errores_y_cierre(self):
        ws = SocketSincronoFalso()
        with mock.patch.object(modulo_sincrono.log, "critical") as critico:
            ws.handle_error(None, ConnectionRefusedError("rechazada"))
            ws.handle_error(None, ValueError("otro"))
        self.assertIn("Could not connect", critico.call_args_list[0][0][0])
        ws.socket, ws.active = mock.MagicMock(), True
        ws.handle_close(None, 1000, "adiós")
        self.assertEqual((ws.socket, ws.active), (None, False))
        ws.socket = mock.MagicMock()
        ws.socket.close.side_effect = RuntimeError("no cierra")
        ws.ws_disconnect()  #se registra, no sale

    def test_hilos_de_verdad(self):
        #los hilos se arrancan de verdad: el de correr el socket termina enseguida si no hay socket
        ws = SocketSincronoFalso()
        hilo = threading.Thread(target=ws.ws_run_forever)
        hilo.start()
        hilo.join(2)
        self.assertFalse(hilo.is_alive())
