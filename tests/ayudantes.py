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
