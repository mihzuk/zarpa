"""Entrar con un sid guardado: AltAmino pide el sid junto con el ID de su cuenta, y se comprueba con el servidor."""

import unittest

from tests.ayudantes import modulo
from zarpa.api._async.auth import AuthModule
from zarpa.api._sync.auth import AuthModule as AuthModuleSincrono
from zarpa.utils.exceptions import InvalidSession


def preparar(clase):
    auth = modulo(clase, {"userProfile": {"uid": "u1", "nickname": "Bigotes"}})
    auth.req.sid = auth.req.userId = None
    conectado = []

    async def conectar():
        conectado.append(True)

    auth.ws_connect = conectar if clase is AuthModule else (lambda: conectado.append(True))
    if clase is AuthModuleSincrono:
        falsas = auth.req

        class Respuesta:
            def json(self):
                return falsas.respuesta

        def pedir(metodo, ruta, datos=None, **opciones):
            falsas.llamadas.append((metodo, ruta, datos))
            return Respuesta()
        falsas.make_request = pedir
    return auth, conectado


class PruebasLoginSid(unittest.IsolatedAsyncioTestCase):
    async def test_asincrono(self):
        auth, conectado = preparar(AuthModule)
        datos = await auth.login_sid("token-al-azar", "u1")
        self.assertEqual((auth.req.sid, auth.req.userId, datos.auid), ("token-al-azar", "u1", "u1"))
        self.assertEqual(datos.user_profile.nickname, "Bigotes")
        self.assertEqual([(m, r) for m, r, _ in auth.req.llamadas], [("GET", "/g/s/account")])
        self.assertEqual(conectado, [True])

    async def test_sesion_invalida_no_se_queda_a_medias(self):
        auth, conectado = preparar(AuthModule)

        async def falla(*args, **kwargs):
            raise InvalidSession("Session is invalid.")
        auth.req.make_async_request = falla
        with self.assertRaises(InvalidSession):
            await auth.login_sid("caducado", "u1")
        self.assertEqual((auth.req.sid, auth.req.userId, conectado), (None, None, []))

    def test_sincrono(self):
        auth, conectado = preparar(AuthModuleSincrono)
        datos = auth.login_sid("token-al-azar", "u1")
        self.assertEqual((auth.req.userId, datos.auid), ("u1", "u1"))
        self.assertEqual(conectado, [True])


if __name__ == "__main__":
    unittest.main()
