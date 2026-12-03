"""La documentación sigue al código: cada función pública de la API sale en docs/funciones.md, y
los ejemplos se pueden compilar."""

import inspect
import py_compile
import unittest
from pathlib import Path

from zarpa.clients._async.client import Client
from zarpa.clients._async.sub_client import SubClient

RAIZ = Path(__file__).resolve().parent.parent
#lo que no es una petición a AltAmino (ajustes internos de la conexión)
INTERNAS = {"set_device", "set_language", "set_sid", "set_userId", "set_user_agent", "update_device",
            "ws_connect", "ws_disconnect"}


def publicas(clase) -> set[str]:
    nombres = set()
    for nombre, funcion in inspect.getmembers(clase, inspect.isfunction):
        modulo = funcion.__module__
        if nombre.startswith("_") or nombre in INTERNAS:
            continue
        if modulo.startswith("zarpa.api.") or modulo.startswith("zarpa.clients."):
            nombres.add(nombre)
    return nombres


class PruebasDocumentacion(unittest.TestCase):
    def test_cada_funcion_sale_en_la_documentacion(self):
        texto = (RAIZ / "docs" / "funciones.md").read_text(encoding="utf-8")
        faltan = sorted(n for n in publicas(Client) | publicas(SubClient) if f"`{n}`" not in texto)
        self.assertEqual(faltan, [], "Añade estas funciones a docs/funciones.md")

    def test_los_enlaces_entre_paginas_existen(self):
        import re
        for pagina in (RAIZ / "docs").glob("*.md"):
            for destino in re.findall(r"\]\(([^)#:]+\.(?:md|py))", pagina.read_text(encoding="utf-8")):
                self.assertTrue((pagina.parent / destino).exists(), f"{pagina.name} enlaza a {destino}, que no existe")

    def test_los_ejemplos_compilan(self):
        ejemplos = list((RAIZ / "ejemplos").glob("*.py"))
        self.assertTrue(ejemplos)
        for ejemplo in ejemplos:
            py_compile.compile(str(ejemplo), doraise=True)


if __name__ == "__main__":
    unittest.main()
