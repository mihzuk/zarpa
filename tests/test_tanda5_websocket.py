"""Tanda 5 del plan (#37): el websocket de las salas en directo. Probado en vivo en la 302 con un chat
de pruebas borrado al terminar; aquí, qué tipo y qué datos manda cada acción y cómo se llaman las respuestas."""

import inspect
import unittest

from zarpa.objects.args import wsEvent, ws_message_methods
from zarpa.ws._async.actions import SocketActions as AccionesAsync
from zarpa.ws._async.handler import MessageHandler
from zarpa.ws.actions import SocketActions as Acciones


class _Generador:
    def next(self):
        return "id-1"


def socket(clase, asincrono):
    enviados = []
    instancia = object.__new__(clase)
    instancia._id_gen = _Generador()
    instancia.userId = "yo"
    if asincrono:
        async def ws_send(req_t, **datos):
            enviados.append((req_t, datos["o"]))
    else:
        def ws_send(req_t, **datos):
            enviados.append((req_t, datos["o"]))
    instancia.ws_send = ws_send
    return instancia, enviados


NUEVAS = ["open_chat", "close_chat", "get_live_users", "mark_chat_read", "request_to_speak", "approve_speaker",
          "reject_speaker", "clear_speak_requests", "remove_presenter"]


class PruebasAcciones(unittest.IsolatedAsyncioTestCase):
    async def test_chats_abiertos_y_leidos(self):
        ws, enviados = socket(AccionesAsync, True)
        await ws.open_chat("c1", 123)
        await ws.close_chat("c1", "123")
        await ws.get_live_users("c1", 123)
        await ws.mark_chat_read("c1", 123)
        self.assertEqual([t for t, _ in enviados], [100, 103, 105, 1001])
        for _, o in enviados:
            self.assertEqual((o["ndcId"], o["threadId"], o["id"]), (123, "c1", "id-1"))
        self.assertIs(enviados[3][1]["markHasRead"], True)

    async def test_pedir_la_palabra(self):
        ws, enviados = socket(AccionesAsync, True)
        await ws.request_to_speak("c1", 123)
        await ws.approve_speaker("c1", 123, "u1")
        await ws.reject_speaker("c1", 123, "u1")
        await ws.reject_speaker("c1", 123)
        await ws.clear_speak_requests("c1", 123)
        await ws.remove_presenter("c1", 123, "u1")
        self.assertEqual([t for t, _ in enviados], [138, 134, 136, 136, 132, 126])
        self.assertEqual(enviados[1][1]["uid"], "u1")
        self.assertEqual([enviados[i][1]["uid"] for i in (2, 3)], ["u1", "yo"])
        self.assertEqual(enviados[5][1]["targetUid"], "u1")

    def test_sincrono(self):
        ws, enviados = socket(Acciones, False)
        ws.request_to_speak("c1", 123)
        ws.remove_presenter("c1", 123, "u1")
        self.assertEqual([t for t, _ in enviados], [138, 126])

    def test_las_mismas_en_las_dos_versiones(self):
        for nombre in NUEVAS:
            self.assertTrue(inspect.iscoroutinefunction(getattr(AccionesAsync, nombre)), nombre)
            self.assertFalse(inspect.iscoroutinefunction(getattr(Acciones, nombre)), nombre)
            self.assertEqual(inspect.signature(getattr(AccionesAsync, nombre)), inspect.signature(getattr(Acciones, nombre)))


class PruebasRespuestas(unittest.IsolatedAsyncioTestCase):
    def test_tienen_nombre_y_evento(self):
        esperados = {102: "live_users", 119: "screening_playlist", 128: "my_presentation_removed", 130: "speak_approved",
                     131: "speak_requests", 139: "speak_request_sent", 201: "live_channel"}
        for t, nombre in esperados.items():
            self.assertEqual(ws_message_methods[t], nombre)
            self.assertEqual(getattr(wsEvent, nombre), nombre)
            self.assertIn(nombre, wsEvent.ALL)

    async def test_llegan_por_su_nombre_y_como_unknown(self):
        manejador = MessageHandler()
        manejador.is_async = True
        llegados = []

        async def por_nombre(ev):
            llegados.append(("nombre", ev.data["threadId"]))

        async def desconocido(ev):
            llegados.append(("unknown", ev.data["threadId"]))
        manejador.event(wsEvent.live_users)(por_nombre)
        manejador.event("unknown")(desconocido)
        await manejador.call({"t": 102, "o": {"threadId": "c1", "userList": []}})
        self.assertEqual(sorted(llegados), [("nombre", "c1"), ("unknown", "c1")])
