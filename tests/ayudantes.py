"""Dobles de prueba: las peticiones no salen a la red, se apuntan y devuelven lo que se les diga."""


class RespuestaFalsa:
    def __init__(self, datos):
        self.datos = datos

    async def json(self):
        return self.datos


class PeticionesFalsas:
    """Sustituye al cliente HTTP (el atributo req de los módulos de la API)."""

    def __init__(self, respuesta=None):
        self.respuesta = respuesta if respuesta is not None else {"api:statuscode": 0}
        self.llamadas = []
        self.userId = "yo"

    async def make_async_request(self, metodo, ruta, datos=None, **opciones):
        self.llamadas.append((metodo, ruta, datos))
        return RespuestaFalsa(self.respuesta)


def modulo(clase, respuesta=None, com_id=123):
    """Un módulo de la API (CommunityBlogsModule...) sin cliente ni conexión, con peticiones falsas."""
    instancia = object.__new__(clase)
    instancia.comId = com_id
    instancia.req = PeticionesFalsas(respuesta)
    return instancia


class PeticionesSincronas(PeticionesFalsas):
    """Lo mismo para la API síncrona (make_request en vez de make_async_request)."""

    def make_request(self, metodo, ruta, datos=None, **opciones):
        self.llamadas.append((metodo, ruta, datos))
        respuesta = self.respuesta

        class Respuesta:
            def json(self):
                return respuesta
        return Respuesta()


def ambos(clase_async, respuesta=None, com_id=123):
    """El mismo módulo en asíncrono y en síncrono (zarpa.api._sync, con el mismo nombre), con peticiones falsas."""
    import importlib
    sincrona = getattr(importlib.import_module(clase_async.__module__.replace("._async", "._sync")), clase_async.__name__)
    asincrono = modulo(clase_async, respuesta, com_id)
    sincrono = object.__new__(sincrona)
    sincrono.comId = com_id
    sincrono.req = PeticionesSincronas(respuesta)
    return asincrono, sincrono


def hacer(resultado):
    """El valor de una llamada, venga de la API asíncrona (corrutina) o de la síncrona."""
    import asyncio
    import inspect
    return asyncio.run(resultado) if inspect.isawaitable(resultado) else resultado
