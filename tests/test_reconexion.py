"""El websocket se reconecta solo: reintentos con espera creciente, conexión caída y lector que la marca."""

import asyncio
import logging
import unittest
from types import SimpleNamespace
from unittest import mock

from aiohttp import ClientConnectionError, WSMsgType

from zarpa.ws._async import socket as modulo
from zarpa.ws._async.socket import Socket

_dormir = asyncio.sleep


def setUpModule():
    logging.disable(logging.CRITICAL)  #los fallos de conexión de estas pruebas son a propósito


def tearDownModule():
    logging.disable(logging.NOTSET)


class SocketFalso(Socket):
    def __init__(self):
        super().__init__()
        self.socket_enable = True
        self.deviceId = "dispositivo"
        self.userId = "yo"
        self.sid = "sid"
        self.language = "es"
        self.proxy = None
        self.connection = None


class ConexionFalsa:
    def __init__(self, mensajes=()):
        self.mensajes = list(mensajes)
        self.enviados = []
        self.cerrada = False

    async def receive(self):
        siguiente = self.mensajes.pop(0)
        if isinstance(siguiente, Exception):
            raise siguiente
        return siguiente

    async def send_json(self, datos):
        if self.cerrada:
            raise ClientConnectionError("cerrada")
        self.enviados.append(datos)

    async def close(self):
        self.cerrada = True


async def _hasta(condicion, vueltas=500):
    for _ in range(vueltas):
        if condicion():
            return
        await _dormir(0)
    raise AssertionError("no llegó a pasar")


class PruebasSupervisor(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.esperas = []

        async def dormir(segundos):
            self.esperas.append(segundos)
            await _dormir(0)

        parche = mock.patch.object(modulo, "asleep", dormir)
        parche.start()
        self.addCleanup(parche.stop)

    async def test_reintenta_con_espera_creciente_y_reconecta_si_se_cae(self):
        ws = SocketFalso()
        intentos = []

        async def abrir():
            intentos.append(1)
            if len(intentos) <= 3:
                raise ClientConnectionError("sin red")
            ws.connection = ConexionFalsa()

        ws._open_connection = abrir
        await ws.ws_connect()
        await _hasta(lambda: ws.connection is not None)
        self.assertEqual(self.esperas[:3], [1, 2, 4])

        ws.connection = None  #se cae: el lector la marca así
        await _hasta(lambda: len(intentos) == 5)
        self.assertIsNotNone(ws.connection)
        self.assertNotIn(8, self.esperas)  #tras conectar, la espera vuelve a empezar

        await ws.ws_shutdown()
        self.assertIsNone(ws.task_supervisor)
        self.assertIsNone(ws.connection)

    async def test_espera_maxima(self):
        ws = SocketFalso()

        async def abrir():
            raise ClientConnectionError("sin red")

        ws._open_connection = abrir
        await ws.ws_connect()
        await _hasta(lambda: len(self.esperas) >= 9)
        await ws.ws_shutdown()
        self.assertEqual(self.esperas[:9], [1, 2, 4, 8, 16, 32, 60, 60, 60])

    async def test_sin_sesion_o_apagado_no_conecta(self):
        ws = SocketFalso()
        ws.sid = None
        await ws.ws_connect()
        self.assertIsNone(ws.task_supervisor)
        ws.sid, ws.socket_enable = "sid", False
        await ws.ws_connect()
        self.assertIsNone(ws.task_supervisor)

    async def test_reconectar_a_la_fuerza(self):
        ws = SocketFalso()
        vieja = ConexionFalsa()
        ws.connection = vieja

        async def abrir():
            ws.connection = ConexionFalsa()

        ws._open_connection = abrir
        await ws.reconnect()
        await _hasta(lambda: ws.connection is not None and ws.connection is not vieja)
        self.assertTrue(vieja.cerrada)
        await ws.ws_shutdown()


class PruebasLector(unittest.IsolatedAsyncioTestCase):
    async def test_entrega_los_mensajes_y_marca_la_conexion_cerrada(self):
        ws = SocketFalso()
        ws.call = mock.AsyncMock()
        ws.connection = ConexionFalsa([
            SimpleNamespace(type=WSMsgType.TEXT, data='{"t": 1000, "o": {}}'),
            SimpleNamespace(type=WSMsgType.TEXT, data="no es json"),
            SimpleNamespace(type=WSMsgType.CLOSED, data=None),
        ])
        await ws.ws_resolve()
        ws.call.assert_awaited_once_with({"t": 1000, "o": {}})
        self.assertIsNone(ws.connection)

    async def test_un_error_del_manejador_no_corta_la_lectura(self):
        ws = SocketFalso()
        ws.call = mock.AsyncMock(side_effect=[ValueError("falla"), None])
        ws.connection = ConexionFalsa([
            SimpleNamespace(type=WSMsgType.TEXT, data='{"t": 1}'),
            SimpleNamespace(type=WSMsgType.TEXT, data='{"t": 2}'),
            SimpleNamespace(type=WSMsgType.ERROR, data=None),
        ])
        await ws.ws_resolve()
        self.assertEqual(ws.call.await_count, 2)

    async def test_error_de_red_marca_la_conexion_caida(self):
        ws = SocketFalso()
        ws.connection = ConexionFalsa([ClientConnectionError("cortada")])
        await ws.ws_resolve()
        self.assertIsNone(ws.connection)

    async def test_enviar_por_una_conexion_rota_la_marca_caida(self):
        ws = SocketFalso()
        conexion = ConexionFalsa()
        ws.connection = conexion
        await ws.ws_send(116, o={"id": 1})
        self.assertEqual(conexion.enviados, [{"t": 116, "o": {"id": 1}}])
        conexion.cerrada = True
        await ws.ws_send(116, o={"id": 2})
        self.assertIsNone(ws.connection)


if __name__ == "__main__":
    unittest.main()
