"""Tanda 6 del plan (#37): el límite de peticiones del cliente y los errores de AltAmino con su código."""

import unittest
from unittest import mock

from zarpa.utils import exceptions as ex
from zarpa.utils.limiter import RateLimiter


class PruebasReglas(unittest.TestCase):
    def test_cada_ruta_en_su_grupo(self):
        lim = RateLimiter()
        casos = {
            ("POST", "/x302/s/blog"): "post-blog",
            ("POST", "/x302/s/item"): "post-blog",
            ("POST", "/g/s/blog"): "post-blog",
            ("POST", "/x302/s/chat/thread/c1/message"): "send-message",
            ("POST", "/x302/s/chat/thread/c1/message/m1"): "edit-message",
            ("POST", "/x302/s/chat/thread"): "create-chat",
            ("DELETE", "/x302/s/chat/thread/c1/member/u1"): "jl-chat",
            ("POST", "/x302/s/blog/b1/comment"): "blog-comment",
            ("POST", "/g/s/user-profile/u1/comment"): "profile-comment",
            ("POST", "/x302/s/blog/b1/tipping"): "tip",
            ("POST", "/x302/s/tipping"): "tip",
            ("PUT", "/x302/s/chat/thread/c1/message/m1/reaction"): "reaction",
            ("POST", "/x302/s/community/join"): "jl-community",
            ("POST", "/g/s/g-flag"): "flag",
            ("POST", "/x302/s/shared-folder/files"): "shared-folder-upload",
            ("POST", "/x302/s/shared-folder/files/f1/comment"): "shared-folder-comment",
        }
        for (metodo, ruta), grupo in casos.items():
            self.assertEqual(lim.rule_for(metodo, ruta).tag, grupo, ruta)

    def test_sin_limite(self):
        lim = RateLimiter()
        for metodo, ruta in (("GET", "/x302/s/blog"), ("GET", "/x302/s/chat/thread/c1/message?size=25"),
                             ("DELETE", "/x302/s/chat/thread/c1/message/m1"), ("POST", "/x302/s/blog/b1/vote")):
            self.assertIsNone(lim.rule_for(metodo, ruta), ruta)
            self.assertEqual(lim.reserve(metodo, ruta, now=0), 0.0)

    def test_la_consulta_no_cuenta(self):
        self.assertEqual(RateLimiter().rule_for("GET", "/x302/s/blog/b1/reaction?start=0").tag, "reaction")


class PruebasEsperas(unittest.TestCase):
    def test_tres_mensajes_por_segundo(self):
        lim = RateLimiter()
        ruta = "/x302/s/chat/thread/c1/message"
        esperas = [lim.reserve("POST", ruta, now=10.0) for _ in range(7)]
        self.assertEqual(esperas, [0, 0, 0, 1, 1, 1, 2])

    def test_la_ventana_se_vacia(self):
        lim = RateLimiter()
        ruta = "/x302/s/blog"
        self.assertEqual(lim.reserve("POST", ruta, now=0.0), 0)
        self.assertAlmostEqual(lim.reserve("POST", ruta, now=0.4), 0.6)
        self.assertEqual(lim.reserve("POST", ruta, now=5.0), 0)

    def test_grupos_separados_y_apagado(self):
        lim = RateLimiter()
        self.assertEqual(lim.reserve("POST", "/x302/s/blog", now=0), 0)
        self.assertEqual(lim.reserve("POST", "/x302/s/blog/b1/comment", now=0), 0)
        lim.enabled = False
        self.assertEqual(lim.reserve("POST", "/x302/s/blog", now=0), 0)

    def test_espera_de_verdad(self):
        lim = RateLimiter()
        with mock.patch("zarpa.utils.limiter.time.sleep") as dormir:
            lim.wait("POST", "/x302/s/chat/thread")
            lim.wait("POST", "/x302/s/chat/thread")
        self.assertEqual(dormir.call_count, 1)
        self.assertGreater(dormir.call_args[0][0], 59)


class PruebasEsperaAsincrona(unittest.IsolatedAsyncioTestCase):
    async def test_no_bloquea(self):
        lim = RateLimiter()
        with mock.patch("zarpa.utils.limiter.asyncio.sleep", new=mock.AsyncMock()) as dormir:
            await lim.wait_async("POST", "/x302/s/blog")
            await lim.wait_async("POST", "/x302/s/blog")
        dormir.assert_awaited_once()


class _Respuesta:
    request = None

    def __init__(self, datos):
        self.datos = datos

    def json(self):
        return self.datos


class _RespuestaAsync(_Respuesta):
    async def json(self):
        return self.datos


class PruebasErrores(unittest.IsolatedAsyncioTestCase):
    def lanzado(self, datos):
        with self.assertRaises(Exception) as ctx:
            ex.checkException(_Respuesta(datos))
        return ctx.exception

    def test_cada_codigo_con_su_error_y_su_codigo(self):
        e = self.lanzado({"api:statuscode": 107, "api:message": "The requested data does not exist."})
        self.assertIsInstance(e, ex.UnexistentData)
        self.assertEqual((e.code, e.message), (107, "The requested data does not exist."))

    def test_los_de_altamino(self):
        for codigo, clase in ((422422, ex.CantProcessData), (10501, ex.ExpiredRequest), (403, ex.Forbidden),
                              (420024, ex.SuspiciousActivity), (1000000, ex.AlreadyExists), (3104, ex.InvalidVerificationCode)):
            self.assertIsInstance(self.lanzado({"api:statuscode": codigo}), clase)

    def test_codigos_con_otro_significado_sin_romper_los_except_viejos(self):
        e = self.lanzado({"api:statuscode": 2001})
        self.assertIsInstance(e, ex.NotEnoughCoinsForAction)
        self.assertIsInstance(e, ex.NotEnoughCoins)
        self.assertIsInstance(e, ex.AlreadyRequestedJoinCommunity)
        self.assertIsInstance(self.lanzado({"api:statuscode": 230}), ex.UserNotMemberOfCommunity)
        self.assertIsInstance(self.lanzado({"api:statuscode": 230}), ex.UserStruck)
        self.assertIsInstance(self.lanzado({"api:statuscode": 500}), ex.InternalServerError)
        self.assertIsInstance(self.lanzado({"api:statuscode": 215}), ex.AlreadyTaken)
        e = self.lanzado({"api:statuscode": 270, "api:message": "Verification Required."})
        self.assertIsInstance(e, ex.RateLimited)
        self.assertIsInstance(e, ex.VerificationRequired)

    def test_peticion_que_el_servidor_no_pudo_leer(self):
        e = self.lanzado({"detail": [{"loc": ["body", "content"], "msg": "field required"}]})
        self.assertIsInstance(e, ex.CantProcessData)
        self.assertEqual(e.code, 422)
        self.assertIn("field required", str(e))

    def test_desconocido(self):
        e = self.lanzado({"api:statuscode": 99999, "api:message": "raro"})
        self.assertIsInstance(e, ex.UnknownError)
        self.assertEqual(e.code, 99999)

    async def test_asincrono(self):
        with self.assertRaises(ex.ActionNotAllowed) as ctx:
            await ex.checkAsyncException(_RespuestaAsync({"api:statuscode": 110, "api:message": "no"}))
        self.assertEqual(ctx.exception.code, 110)
