"""La API síncrona: generada desde la asíncrona, al día y con las mismas funciones."""

import inspect
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

from zarpa import Page, paginate_sync
from zarpa.clients._async.client import Client as ClienteAsync
from zarpa.clients._async.sub_client import SubClient as SubClientAsync
from zarpa.clients.client import Client
from zarpa.clients.sub_client import SubClient

RAIZ = Path(__file__).resolve().parent.parent
#lo propio del websocket asíncrono, que el síncrono hace a su manera
SOLO_ASYNC = {"socket_wait", "ws_shutdown", "reconnect", "ws_resolve", "command_validator"}


def publicas(clase) -> set[str]:
    return {n for n, _ in inspect.getmembers(clase, inspect.isfunction) if not n.startswith("_")}


class Peticiones:
    def __init__(self, respuesta):
        self.respuesta = respuesta
        self.llamadas = []
        self.userId = "uid-bot"

    def make_request(self, metodo, ruta, datos=None, **opciones):
        self.llamadas.append((metodo, ruta, datos))
        return SimpleNamespace(json=lambda: self.respuesta)


class PruebasSincrono(unittest.TestCase):
    def test_lo_generado_esta_al_dia(self):
        resultado = subprocess.run([sys.executable, str(RAIZ / "herramientas" / "sincrono.py"), "--check"],
                                   capture_output=True, text=True)
        self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)

    def test_mismas_funciones_que_el_asincrono(self):
        for sincrona, asincrona in ((Client, ClienteAsync), (SubClient, SubClientAsync)):
            faltan = publicas(asincrona) - publicas(sincrona) - SOLO_ASYNC
            self.assertEqual(faltan, set(), sincrona.__name__)

    def test_las_funciones_no_son_corrutinas(self):
        for clase in (Client, SubClient):
            for nombre in publicas(clase):
                self.assertFalse(inspect.iscoroutinefunction(getattr(clase, nombre)), nombre)

    def test_una_peticion_de_verdad(self):
        req = Peticiones({"blogList": [{"blogId": "a"}, {"blogId": "b"}]})
        sub = SubClient(SimpleNamespace(req=req), comId=123)
        blogs = sub.get_user_blogs("u1", size=2)
        self.assertEqual([b.blogId for b in blogs], ["a", "b"])
        self.assertEqual(req.llamadas[0][:2], ("GET", "/x123/s/blog?type=user&q=u1&start=0&size=2"))

    def test_paginar_en_sincrono(self):
        def miembros(start=0, size=25):
            return list(range(start, min(start + size, 5)))
        self.assertEqual(list(paginate_sync(miembros, size=2)), [0, 1, 2, 3, 4])
        paginas = {None: Page([1], "t"), "t": Page([2], None)}
        self.assertEqual(list(paginate_sync(lambda size=25, pageToken=None: paginas[pageToken])), [1, 2])
        self.assertEqual(list(paginate_sync(miembros, size=2, limit=3)), [0, 1, 2])


if __name__ == "__main__":
    unittest.main()
