"""El cliente síncrono (generado por herramientas/sincrono.py) hace lo mismo que el asíncrono.

Cada función pública de la API se llama en sus dos versiones con los mismos argumentos y unas
peticiones falsas: las dos tienen que mandar exactamente las mismas peticiones (método, ruta, datos,
cabeceras) y acabar igual (el mismo tipo de resultado o el mismo error).
"""

import importlib
import inspect
import io
import re
import unittest
from pathlib import Path

from zarpa.api.base import AsyncBaseClass

RAIZ = Path(__file__).resolve().parent.parent / "zarpa" / "api" / "_async"
MODULOS = sorted(
    ".".join(p.relative_to(RAIZ).with_suffix("").parts)
    for p in RAIZ.rglob("*.py") if p.name != "__init__.py"
)
_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


class Todo(dict):
    """Una respuesta que tiene de todo: cualquier clave que falte es otra respuesta vacía."""

    def __missing__(self, clave):
        return Todo()

    def get(self, clave, defecto=None):
        return self[clave] if clave in self else (Todo() if defecto is None else defecto)


def _normalizar(valor):
    #la hora y los identificadores aleatorios cambian entre una llamada y otra
    if isinstance(valor, dict):
        return {k: _normalizar(v) for k, v in valor.items() if k != "timestamp"}
    if isinstance(valor, list):
        return [_normalizar(v) for v in valor]
    if isinstance(valor, str) and _UUID.match(valor):
        return "UUID"
    return valor


class _Respuesta:
    def __init__(self, asincrona):
        self.asincrona = asincrona

    def json(self):
        if self.asincrona:
            async def leer():
                return Todo()
            return leer()
        return Todo()


class PeticionesFalsas:
    def __init__(self):
        self.llamadas = []
        self.userId = "yo"
        self.sid = "sid"
        self.deviceId = "19" + "0" * 80
        self.user_agent = "zarpa"
        self.language = "es"
        self.accept_language = "es-ES"
        self.proxy = None

    def _apuntar(self, metodo, ruta=None, datos=None, allowed_code=200, headers=None, api=None):
        cuerpo = _normalizar(datos) if isinstance(datos, dict) else datos
        self.llamadas.append((metodo, ruta, cuerpo, sorted((headers or {}).items()), api))

    async def make_async_request(self, *args, **kwargs):
        self._apuntar(*args, **kwargs)
        return _Respuesta(True)

    def make_request(self, *args, **kwargs):
        self._apuntar(*args, **kwargs)
        return _Respuesta(False)


def _ejemplo(parametro):
    """Un valor de ejemplo según el tipo que pide el parámetro."""
    tipo = str(parametro.annotation)
    if "BinaryIO" in tipo or "bytes" in tipo or "IO" in tipo:
        return b"\x89PNG\r\n\x1a\n" + b"0" * 32
    if tipo.startswith("list"):
        return ["a1"]
    if tipo.startswith("dict"):
        return {"k": "v"}
    if tipo.startswith("bool"):
        return True
    if tipo.startswith("int"):
        return 1
    if tipo.startswith("float"):
        return 1.0
    return "a1"


def _archivo():
    archivo = io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"0" * 32)
    archivo.name = "foto.png"
    return archivo


#argumentos con la forma que piden algunas funciones, para que lleguen a mandar la petición
EXTRA = {
    "login": lambda: {"password": "clave"},
    "send_media": lambda: {"file": _archivo()},
    "upload_media": lambda: {"fileType": "image/png"},
    "feature": lambda: {"blogId": "a1"},
    "unfeature": lambda: {"blogId": "a1"},
    "hide": lambda: {"blogId": "a1"},
    "unhide": lambda: {"blogId": "a1"},
    "edit_titles": lambda: {"titles": [{"Título": "#ffffff"}]},
    "create_quiz": lambda: {"questions": [{"question": "¿?", "answers": ["sí", "no"], "correct": 0}]},
}


def _argumentos(funcion):
    args = {}
    for nombre, parametro in inspect.signature(funcion).parameters.items():
        if nombre == "self" or parametro.kind in (parametro.VAR_POSITIONAL, parametro.VAR_KEYWORD):
            continue
        if parametro.default is parametro.empty:
            args[nombre] = _ejemplo(parametro)
    if funcion.__name__ in EXTRA:
        args.update(EXTRA[funcion.__name__]())
    return args


def _instancia(clase):
    objeto = object.__new__(clase)
    objeto.req = PeticionesFalsas()
    objeto.comId = 123
    return objeto


def _clases(modulo):
    return [c for _, c in inspect.getmembers(modulo, inspect.isclass)
            if c.__module__ == modulo.__name__ and issubclass(c, AsyncBaseClass)]


def _funciones(clase):
    return [(nombre, f) for nombre, f in inspect.getmembers(clase, inspect.iscoroutinefunction)
            if not nombre.startswith("_") and nombre in clase.__dict__]


class PruebasSincronoIgual(unittest.IsolatedAsyncioTestCase):
    async def test_mismas_peticiones_y_mismo_final(self):
        comprobadas = 0
        for nombre in MODULOS:
            asincrono = importlib.import_module(f"zarpa.api._async.{nombre}")
            sincrono = importlib.import_module(f"zarpa.api._sync.{nombre}")
            for clase in _clases(asincrono):
                gemela = getattr(sincrono, clase.__name__)
                for metodo, funcion in _funciones(clase):
                    with self.subTest(f"{nombre}.{clase.__name__}.{metodo}"):
                        a, s = _instancia(clase), _instancia(gemela)
                        try:
                            fin_a = type(await getattr(a, metodo)(**_argumentos(funcion))).__name__
                        except Exception as error:
                            fin_a = f"error {type(error).__name__}"
                        try:
                            fin_s = type(getattr(s, metodo)(**_argumentos(funcion))).__name__
                        except Exception as error:
                            fin_s = f"error {type(error).__name__}"
                        self.assertEqual(a.req.llamadas, s.req.llamadas)
                        self.assertEqual(fin_a, fin_s)
                        comprobadas += 1
        self.assertGreater(comprobadas, 300)

    async def test_casi_todas_llegan_a_pedir(self):
        #las que no mandan nada con estos argumentos no las vigila la prueba de arriba
        sin_peticion = []
        for nombre in MODULOS:
            for clase in _clases(importlib.import_module(f"zarpa.api._async.{nombre}")):
                for metodo, funcion in _funciones(clase):
                    objeto = _instancia(clase)
                    try:
                        await getattr(objeto, metodo)(**_argumentos(funcion))
                    except Exception:
                        pass
                    if not objeto.req.llamadas:
                        sin_peticion.append(f"{clase.__name__}.{metodo}")
        self.assertLessEqual(len(sin_peticion), 10, sin_peticion)


if __name__ == "__main__":
    unittest.main()
