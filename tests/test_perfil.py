"""edit_profile: nombre, foto, biografía, fondo (color e imagen) y galería (probado en vivo el 2026-12-04)."""

import unittest

from tests.ayudantes import modulo
from zarpa.api._async.sub.users import CommunityUsersModule

FONDO = [[100, "https://media.altamino.top/fondo.jpg", None]]


def perfil_actual(color="#111111", fondo=FONDO):
    return {"userProfile": {"uid": "yo", "nickname": "Bigotes",
                            "extensions": {"style": {"backgroundColor": color, "backgroundMediaList": fondo}}}}


class PruebasEditarPerfil(unittest.IsolatedAsyncioTestCase):
    async def test_lo_de_siempre_sin_leer_el_perfil(self):
        u = modulo(CommunityUsersModule, perfil_actual())
        perfil = await u.edit_profile(nickname="Bigotes", content="bio", gallery=["https://media.altamino.top/a.jpg"])
        self.assertEqual(perfil.nickname, "Bigotes")
        self.assertEqual(len(u.req.llamadas), 1)
        metodo, ruta, datos = u.req.llamadas[0]
        self.assertEqual((metodo, ruta), ("POST", "/x123/s/user-profile/yo"))
        self.assertEqual(datos["mediaList"], [[100, "https://media.altamino.top/a.jpg", None]])
        #sin tocar el fondo no se manda nada de él (AltAmino lo borraría)
        self.assertNotIn("extensions", datos)

    async def test_cambiar_el_color_conserva_la_imagen(self):
        u = modulo(CommunityUsersModule, perfil_actual())
        await u.edit_profile(backgroundColor="#ECCA41")
        self.assertEqual(u.req.llamadas[0][:2], ("GET", "/x123/s/user-profile/yo"))
        estilo = u.req.llamadas[1][2]["extensions"]["style"]
        self.assertEqual(estilo, {"backgroundColor": "#ECCA41", "backgroundMediaList": FONDO})

    async def test_cambiar_la_imagen_conserva_el_color(self):
        u = modulo(CommunityUsersModule, perfil_actual())
        await u.edit_profile(backgroundImage="https://media.altamino.top/otro.jpg")
        estilo = u.req.llamadas[1][2]["extensions"]["style"]
        self.assertEqual(estilo, {"backgroundColor": "#111111",
                                  "backgroundMediaList": [[100, "https://media.altamino.top/otro.jpg", None]]})

    async def test_quitar_la_imagen(self):
        u = modulo(CommunityUsersModule, perfil_actual())
        await u.edit_profile(backgroundImage="")
        self.assertEqual(u.req.llamadas[1][2]["extensions"]["style"], {"backgroundColor": "#111111"})

    async def test_sin_fondo_antes(self):
        u = modulo(CommunityUsersModule, {"userProfile": {"uid": "yo"}})
        await u.edit_profile(backgroundColor="#000000")
        self.assertEqual(u.req.llamadas[1][2]["extensions"]["style"], {"backgroundColor": "#000000"})
