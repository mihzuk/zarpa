"""Los clientes de verdad (no solo los módulos sueltos): fallos que salieron al tiparlos."""

import unittest
from types import SimpleNamespace

from zarpa.ws._async.handler import MessageHandler as ManejadorAsync
from zarpa.ws.handler import MessageHandler as Manejador

from tests.ayudantes import PeticionesFalsas
from zarpa.clients._async.sub_client import SubClient as SubClientAsync
from zarpa.clients.sub_client import SubClient
from zarpa.objects.args import ProxyConfig, wsEvent


class PeticionesSincronas:
    def __init__(self):
        self.llamadas = []
        self.userId = "uid-bot"

    def make_request(self, metodo, ruta, datos=None, **opciones):
        self.llamadas.append((metodo, ruta, datos, opciones))
        return SimpleNamespace(json=lambda: {"api:statuscode": 0})


class PruebasSubClient(unittest.IsolatedAsyncioTestCase):
    async def test_el_subclient_asincrono_sube_bytes(self):
        #antes, al crearlo se cambiaba su upload_media por el del cliente, que no aceptaba bytes
        req = PeticionesFalsas({"mediaValue": "https://img/1.png"})
        sub = SubClientAsync(SimpleNamespace(req=req), comId=123)
        media = await sub.upload_media(b"png", "image/png")
        self.assertEqual(media.mediaValue, "https://img/1.png")
        self.assertEqual(req.llamadas, [("POST", "/g/s/media/upload", b"png")])

    def test_el_subclient_sincrono_sube_bytes(self):
        req = PeticionesSincronas()
        SubClient(SimpleNamespace(req=req), comId=123).upload_media(b"png", "image/png")
        metodo, ruta, datos, opciones = req.llamadas[0]
        self.assertEqual((metodo, ruta, datos), ("POST", "/g/s/media/upload", b"png"))
        self.assertEqual(opciones["headers"], {"Content-Type": "image/png"})

    def test_entrar_y_salir_de_un_chat_en_sincrono(self):
        #antes pasaba un argumento que no existe (content_type) y fallaba siempre
        req = PeticionesSincronas()
        sub = SubClient(SimpleNamespace(req=req), comId=123)
        sub.join_chat("c1")
        sub.leave_chat("c1")
        self.assertEqual([(m, r) for m, r, _, _ in req.llamadas],
                         [("POST", "/x123/s/chat/thread/c1/member/uid-bot"), ("DELETE", "/x123/s/chat/thread/c1/member/uid-bot")])
        for _, _, _, opciones in req.llamadas:
            self.assertEqual(opciones["headers"], {"Content-Type": "application/x-www-form-urlencoded"})


class PruebasEventos(unittest.IsolatedAsyncioTestCase):
    def manejador(self, clase, asincrono):
        manejador = clase()
        manejador.is_async = asincrono
        manejador.get_community_client = lambda *a, **k: None
        return manejador

    async def test_escribiendo_y_grabando_llegan(self):
        #AltAmino manda las acciones en una lista; antes eso rompía el manejador
        manejador, vistos = self.manejador(ManejadorAsync, True), []

        async def anotar(evento):
            vistos.append(evento)
        for tipo in ("typing_start", "recording_start", "typing_end"):
            manejador.add_handler(tipo, anotar)
        await manejador.call({"t": 304, "o": {"actions": ["Typing"], "threadId": "c1", "ndcId": 1}})
        await manejador.call({"t": 304, "o": {"actions": ["Recording"], "threadId": "c1", "ndcId": 1}})
        await manejador.call({"t": 306, "o": {"actions": ["Typing"], "threadId": "c1", "ndcId": 1}})
        self.assertEqual(len(vistos), 3)

    def test_escribiendo_en_sincrono(self):
        manejador, vistos = self.manejador(Manejador, False), []
        manejador.add_handler("typing_start", vistos.append)
        manejador.call({"t": 304, "o": {"actions": ["Typing"], "threadId": "c1", "ndcId": 1}})
        self.assertEqual(len(vistos), 1)


class PruebasArgumentos(unittest.TestCase):
    def test_los_eventos_valen_su_nombre(self):
        self.assertEqual(wsEvent.on_text_message, "on_text_message")
        self.assertEqual(wsEvent.ANY, "ANY")
        self.assertIn("on_delete_message", wsEvent.ALL)
        self.assertNotIn("ALL", wsEvent.ALL)
        #como antes, la lista también está en __slots__
        self.assertEqual(tuple(wsEvent.__slots__), wsEvent.ALL)

    def test_proxy_desde_enlace(self):
        proxy = ProxyConfig.from_url("socks5://yo:clave@1.2.3.4:1080")
        self.assertEqual((proxy.host, proxy.port, proxy.username), ("1.2.3.4", 1080, "yo"))
        with self.assertRaises(ValueError):
            ProxyConfig.from_url("socks5://sin-puerto")


if __name__ == "__main__":
    unittest.main()
