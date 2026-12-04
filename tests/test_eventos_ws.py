"""Los eventos del websocket en los dos clientes: manejadores, middlewares, comandos, errores y routers.
Y las acciones del websocket: la versión síncrona manda lo mismo que la asíncrona."""

import inspect
import unittest

from zarpa import AsyncClient, Client
from zarpa.objects.args import wsEvent
from zarpa.ws.router import Router
from zarpa.ws._async.actions import SocketActions as AccionesAsync
from zarpa.ws._async.router import AsyncRouter
from zarpa.ws.actions import SocketActions as Acciones

DISPOSITIVO = "19" + "0" * 80


def texto(contenido, tipo=0, media=0):
    return {"t": 1000, "o": {"ndcId": 302, "chatMessage": {
        "type": tipo, "mediaType": media, "content": contenido, "threadId": "c1", "messageId": "m1",
        "author": {"uid": "u1", "nickname": "Ana"}}}}


ESCRIBIENDO = {"t": 304, "o": {"ndcId": 302, "threadId": "c1", "actions": ["Typing"]}}
DEJA_DE_ESCRIBIR = {"t": 306, "o": {"ndcId": 302, "threadId": "c1", "actions": "Typing"}}
NOTIFICACION = {"t": 10, "o": {"ndcId": 302, "payload": {"notifType": 1}}}
RARO = {"t": 99999, "o": {"ndcId": 302}}


class PruebasEventosAsincronos(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.cliente = AsyncClient(deviceId=DISPOSITIVO, socket_enable=False)
        self.vistos = []

    async def test_eventos_y_middlewares(self):
        c, vistos = self.cliente, self.vistos

        @c.event(wsEvent.on_text_message)
        async def mensaje(e):
            vistos.append(("texto", e.message.content, e.comId))

        @c.event(wsEvent.ANY)
        async def todo(e):
            vistos.append(("cualquiera",))

        @c.event("typing_start")
        async def escribe(e):
            vistos.append(("escribe",))

        @c.event("typing_end")
        async def deja(e):
            vistos.append(("deja",))

        @c.event("on_user_membership")
        async def miembro(e):
            vistos.append(("miembro",))

        @c.event("unknown")
        async def raro(e):
            vistos.append(("raro",))

        @c.middleware(wsEvent.on_text_message)
        async def filtro(e):
            return e.message.content != "bloqueado"

        for datos in (texto("hola"), texto("bloqueado"), ESCRIBIENDO, DEJA_DE_ESCRIBIR, NOTIFICACION, RARO, {"t": 1000}):
            await c.call(datos)
        self.assertEqual(vistos, [
            ("cualquiera",), ("texto", "hola", 302),
            ("cualquiera",), ("escribe",),
            ("cualquiera",), ("deja",),
            ("cualquiera",), ("miembro",),
            ("cualquiera",), ("raro",),
        ])

    async def test_errores_en_manejadores_y_middlewares(self):
        c, vistos = self.cliente, self.vistos

        @c.event(wsEvent.on_text_message)
        async def falla(e):
            raise ValueError("manejador")

        @c.middleware()
        async def falla_tambien(e):
            raise KeyError("middleware")

        await c.call(texto("hola"))  #sin manejador de errores: se registra y sigue

        @c.error_handler()
        async def al_fallar(error, e):
            vistos.append(type(error).__name__)

        await c.call(texto("hola"))
        self.assertEqual(vistos, ["KeyError", "ValueError"])

    async def test_comandos_y_routers(self):
        c, vistos = self.cliente, self.vistos
        router = AsyncRouter()

        @router.command(["!dado", "!d"])
        async def dado(e):
            vistos.append(("dado", e.message.content))

        @router.middleware()
        async def pasa(e):
            return True

        otro = AsyncRouter()
        otro.add_handler(wsEvent.on_text_message, self._apuntar)
        c.add_routers(router, otro)
        self.assertEqual(len(c.handlers[wsEvent.on_text_message]), 2)
        self.assertTrue(c.is_command("!DADO 6"))
        self.assertFalse(c.is_command("hola"))
        self.assertFalse(c.is_command(""))
        await c.call(texto("!dado 20"))
        await c.call(texto("nada"))
        await c.call(texto(None, media=100))
        self.assertEqual(vistos.count(("dado", "20")), 1)
        self.assertEqual(vistos.count("apuntado"), 2)  #el tercero es una imagen, no un texto

    async def _apuntar(self, e):
        self.vistos.append("apuntado")


class PruebasEventosSincronos(unittest.TestCase):
    def test_eventos_comandos_y_errores(self):
        c = Client(deviceId=DISPOSITIVO, socket_enable=False)
        vistos = []
        c.add_handler(wsEvent.on_text_message, lambda e: vistos.append(("texto", e.message.content)))
        c.add_handler("typing_start", lambda e: vistos.append(("escribe",)))
        c.add_command(["!hola"], lambda e: vistos.append(("comando", e.message.content)))
        c.add_middleware(wsEvent.on_text_message, lambda e: e.message.content != "bloqueado")
        c.add_middleware("on_user_membership", lambda e: 1 / 0)

        def falla(e):
            raise ValueError("x")
        c.add_handler("on_user_membership", falla)
        c.call(texto("!hola mundo"))
        c.call(texto("bloqueado"))
        c.call(ESCRIBIENDO)
        c.call(NOTIFICACION)  #sin manejador de errores: se registra
        c.add_error_handler(lambda error, e: vistos.append(type(error).__name__))
        c.call(NOTIFICACION)
        c.call({"t": 1000})
        self.assertEqual(vistos, [("texto", "!hola mundo"), ("comando", "mundo"), ("escribe",), "ZeroDivisionError", "ValueError"])
        self.assertTrue(c.is_command("!hola"))

    def test_router_sincrono(self):
        router = Router()
        router.add_command(["!a"], lambda e: None)
        router.add_command(["!b"], lambda e: None)
        router.add_middleware("x", lambda e: True)
        router.add_middleware("x", lambda e: True)
        self.assertEqual(len(router.handlers[wsEvent.on_text_message]), 2)
        self.assertTrue(router.is_command("!b"))
        self.assertFalse(Router().is_command("!b"))


def _ejemplo(parametro):
    tipo = str(parametro.annotation)
    if tipo.startswith("int"):
        return 302
    if tipo.startswith("list"):
        return [("vid", "título")]
    if tipo.startswith("bool"):
        return True
    return "a1"


class PruebasAccionesIguales(unittest.IsolatedAsyncioTestCase):
    def acciones(self, clase, asincrono):
        enviados = []
        objeto = object.__new__(clase)
        objeto.userId = "yo"

        class Ids:
            def next(self):
                return "id"
        objeto._id_gen = Ids()
        if asincrono:
            async def enviar(req_t, **datos):
                enviados.append((req_t, datos))
        else:
            def enviar(req_t, **datos):
                enviados.append((req_t, datos))
        objeto.ws_send = enviar
        return objeto, enviados

    async def test_mismos_mensajes(self):
        comprobadas = 0
        for nombre, funcion in inspect.getmembers(AccionesAsync, inspect.iscoroutinefunction):
            if nombre.startswith("_") or nombre not in AccionesAsync.__dict__ or nombre in ("call", "create_socket_event"):
                continue
            with self.subTest(nombre):
                args = {n: _ejemplo(p) for n, p in inspect.signature(funcion).parameters.items()
                        if n != "self" and p.default is p.empty}
                if nombre == "browsing_blogs":
                    args["blogId"] = "b1"
                a, enviados_a = self.acciones(AccionesAsync, True)
                s, enviados_s = self.acciones(Acciones, False)
                await getattr(a, nombre)(**args)
                getattr(s, nombre)(**args)
                self.assertTrue(enviados_a)
                self.assertEqual(enviados_a, enviados_s)
                comprobadas += 1
        self.assertGreater(comprobadas, 15)


if __name__ == "__main__":
    unittest.main()
