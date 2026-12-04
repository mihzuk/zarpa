"""Lo propio de la app de AltAmino (probado en vivo con la cuenta de un bot, dejándolo todo como
estaba): cosméticos, color de títulos, insignias, personajes, modo RPG, nota y música del perfil,
check-in de todas las comunidades y mensajes de ver una vez. Aquí se comprueba qué ruta y qué datos
manda cada función."""

import base64
import io
import unittest

from herramientas import cobertura
from tests.ayudantes import modulo
from zarpa.api._async.communities import GlobalCommunitiesModule
from zarpa.api._async.sub.extras import AltAminoExtrasModule
from zarpa.utils import exceptions

COSMETICOS = {"cosmetics": {"plus": False, "nameStyle": {"colors": ["#FF8A3D"]}, "profileEffect": None,
                            "effectCatalog": [{"effectId": "confetti", "label": "Confetti"}]}}


class PruebasCosmeticos(unittest.IsolatedAsyncioTestCase):
    async def test_leer(self):
        m = modulo(AltAminoExtrasModule, COSMETICOS)
        cosmeticos = await m.get_cosmetics()
        self.assertEqual(cosmeticos["nameStyle"], {"colors": ["#FF8A3D"]})
        self.assertEqual(m.req.llamadas[0][:2], ("GET", "/x123/s/cosmetics/me"))

    async def test_global(self):
        m = modulo(AltAminoExtrasModule, {}, com_id=0)
        self.assertEqual(await m.get_cosmetics(), {})
        self.assertEqual(m.req.llamadas[0][1], "/x0/s/cosmetics/me")  #el requester lo pasa a /g/s

    async def test_color_del_nombre_solo_manda_el_nombre(self):
        m = modulo(AltAminoExtrasModule, COSMETICOS)
        await m.set_name_color(["#3DA5FF", "#FF8A3D"])
        await m.set_name_color(None)
        (metodo, ruta, datos), (_, _, quitar) = m.req.llamadas
        self.assertEqual((metodo, ruta), ("POST", "/x123/s/cosmetics/me"))
        self.assertEqual(datos, {"nameStyle": {"colors": ["#3DA5FF", "#FF8A3D"]}})
        self.assertEqual(quitar, {"nameStyle": None})

    async def test_efecto(self):
        m = modulo(AltAminoExtrasModule, COSMETICOS)
        await m.set_profile_effect("confetti")
        await m.set_profile_effect(None)
        await m.buy_profile_effect("fx-1")
        poner, quitar, comprar = m.req.llamadas
        self.assertEqual(poner[2], {"profileEffect": {"effectId": "confetti"}})
        self.assertEqual(quitar[2], {"profileEffect": None})
        self.assertEqual(comprar[:2], ("POST", "/g/s/cosmetics/effects/fx-1/purchase"))

    async def test_color_de_un_titulo(self):
        m = modulo(AltAminoExtrasModule, {"titleList": [], "canManage": True})
        self.assertTrue((await m.get_title_colors())["canManage"])
        await m.set_title_color("Staff", ["#FF8A3D"])
        await m.set_title_color("Staff", [])
        _, poner, quitar = m.req.llamadas
        self.assertEqual(poner, ("POST", "/x123/s/title-name-color", {"title": "Staff", "nameStyle": {"colors": ["#FF8A3D"]}}))
        self.assertEqual(quitar[2], {"title": "Staff", "nameStyle": None})


class PruebasRolesCosmeticos(unittest.IsolatedAsyncioTestCase):
    async def test_crear_editar_y_borrar(self):
        m = modulo(AltAminoExtrasModule, {"roleList": [{"roleId": "r1", "name": "Vino"}]})
        self.assertEqual((await m.get_cosmetic_roles())[0]["roleId"], "r1")
        await m.create_cosmetic_role("Vino", ["#722F37"], 2000)
        await m.edit_cosmetic_role("r1", "Vino", ["#722F37", "#000000"], -5)
        await m.delete_cosmetic_role("r1")
        leer, crear, editar, borrar = m.req.llamadas
        self.assertEqual(leer[:2], ("GET", "/x123/s/cosmetic-role"))
        self.assertEqual(crear, ("POST", "/x123/s/cosmetic-role", {"name": "Vino", "colors": ["#722F37"], "position": 1000}))
        self.assertEqual(editar[1:], ("/x123/s/cosmetic-role/r1", {"name": "Vino", "colors": ["#722F37", "#000000"], "position": 0}))
        self.assertEqual(borrar[:2], ("DELETE", "/x123/s/cosmetic-role/r1"))

    async def test_sin_roles(self):
        self.assertEqual(await modulo(AltAminoExtrasModule, {}).get_cosmetic_roles(), [])

    async def test_dar_roles_a_un_miembro(self):
        m = modulo(AltAminoExtrasModule, {})
        await m.set_member_cosmetic_roles("u1", ["r1", "r2"])
        self.assertEqual(m.req.llamadas[0], ("POST", "/x123/s/user-profile/u1/cosmetic-role", {"roleIds": ["r1", "r2"]}))
        with self.assertRaises(exceptions.WrongType):
            await m.set_member_cosmetic_roles("u1", ["r"] * 6)
        self.assertEqual(len(m.req.llamadas), 1)


class PruebasInsignias(unittest.IsolatedAsyncioTestCase):
    async def test_leer_y_elegir(self):
        m = modulo(AltAminoExtrasModule, {"badgeState": {"selection": {"kind": "none"}}})
        self.assertEqual((await m.get_profile_badges())["selection"], {"kind": "none"})
        await m.select_profile_badge("granted", badgeId="b1")
        leer, elegir = m.req.llamadas
        self.assertEqual(leer[:2], ("GET", "/g/s/profile-badge/me"))
        self.assertEqual(elegir, ("POST", "/g/s/profile-badge/select", {"kind": "granted", "badgeId": "b1"}))

    async def test_sin_estado(self):
        self.assertEqual(await modulo(AltAminoExtrasModule, {}).get_profile_badges(), {})


class PruebasPersonajes(unittest.IsolatedAsyncioTestCase):
    async def test_crear(self):
        m = modulo(AltAminoExtrasModule, {"personaId": "p1", "name": "Gato"})
        persona = await m.create_persona("Gato", "Un gato", {"Raza": "Gato", "Edad": "3"}, icon="https://i", wikiId="w1")
        self.assertEqual(persona["personaId"], "p1")
        metodo, ruta, datos = m.req.llamadas[0]
        self.assertEqual((metodo, ruta), ("POST", "/x123/s/chat-persona"))
        self.assertEqual(datos, {"name": "Gato", "bio": "Un gato", "icon": "https://i", "ndcId": 123,
                                 "attributes": [{"name": "Raza", "value": "Gato"}, {"name": "Edad", "value": "3"}],
                                 "wiki": {"ndcId": 123, "itemId": "w1"}})

    async def test_en_el_global_no_lleva_comunidad(self):
        m = modulo(AltAminoExtrasModule, {}, com_id=0)
        await m.create_persona("Gato")
        self.assertEqual(m.req.llamadas[0][2], {"name": "Gato", "bio": "", "attributes": []})

    async def test_leer_editar_y_borrar(self):
        m = modulo(AltAminoExtrasModule, {"persona": {"personaId": "p1"}, "personaList": [{"personaId": "p1"}]})
        self.assertEqual(await m.get_persona("p1"), {"personaId": "p1"})
        self.assertEqual(await m.get_personas(), [{"personaId": "p1"}])
        await m.edit_persona("p1", "Otro")
        await m.delete_persona("p1")
        rutas = [(metodo, ruta) for metodo, ruta, _ in m.req.llamadas]
        self.assertEqual(rutas, [("GET", "/x123/s/chat-persona/p1"), ("GET", "/x123/s/chat-persona"),
                                 ("POST", "/x123/s/chat-persona/p1"), ("DELETE", "/x123/s/chat-persona/p1")])

    async def test_hablar_como_personaje(self):
        m = modulo(AltAminoExtrasModule, {"message": {"messageId": "m1"}})
        mensaje = await m.send_message_as_persona("c1", "Hola", "p1", replyId="m0")
        self.assertEqual(mensaje.messageId, "m1")
        metodo, ruta, datos = m.req.llamadas[0]
        self.assertEqual((metodo, ruta), ("POST", "/x123/s/chat/thread/c1/message"))
        self.assertEqual(datos["extensions"], {"altaminoPersona": {"personaId": "p1"}})
        self.assertEqual((datos["content"], datos["type"], datos["replyMessageId"]), ("Hola", 0, "m0"))

    async def test_modo_rpg(self):
        m = modulo(AltAminoExtrasModule, {"threadId": "c1", "rpgMode": False})
        await m.set_rpg_mode("c1", False)
        self.assertEqual(m.req.llamadas[0], ("POST", "/x123/s/chat/thread/c1/rpg-mode", {"enabled": False}))


class PruebasPerfil(unittest.IsolatedAsyncioTestCase):
    async def test_nota(self):
        m = modulo(AltAminoExtrasModule, {"note": {"text": "Hola", "border": "gold"}})
        self.assertEqual((await m.get_profile_note())["text"], "Hola")
        await m.set_profile_note("Hola", hours=2, gold=True)
        await m.set_profile_note("Sin horas")
        await m.set_profile_note(None)
        _, con_horas, sin_horas, quitar = m.req.llamadas
        self.assertEqual(con_horas, ("POST", "/x123/s/profile-note", {"note": {"text": "Hola", "border": "gold", "hours": 2}}))
        self.assertEqual(sin_horas[2], {"note": {"text": "Sin horas", "border": "none"}})
        self.assertEqual(quitar[2], {"note": None})

    async def test_musica(self):
        m = modulo(AltAminoExtrasModule, {"music": None})
        self.assertIsNone(await m.get_profile_music())
        await m.get_profile_music("u1")
        self.assertEqual([r for _, r, _ in m.req.llamadas], ["/x123/s/user-profile/yo/music", "/x123/s/user-profile/u1/music"])


class PruebasVerUnaVez(unittest.IsolatedAsyncioTestCase):
    async def test_mandar(self):
        m = modulo(AltAminoExtrasModule, {"message": {"extensions": {"viewOnceId": "v1"}}})
        await m.send_view_once("c1", b"\x89PNG", caption="mira", replyId="m0")
        await m.send_view_once("c1", io.BytesIO(b"video"), video=True)
        (metodo, ruta, datos), (_, _, video) = m.req.llamadas
        self.assertEqual((metodo, ruta), ("POST", "/x123/s/chat/thread/c1/view-once"))
        self.assertEqual(base64.b64decode(datos["data"]), b"\x89PNG")
        self.assertEqual((datos["video"], datos["caption"], datos["replyMessageId"]), (False, "mira", "m0"))
        self.assertIsInstance(datos["clientRefId"], int)  #la app lo manda numérico
        self.assertTrue(video["video"])
        self.assertNotIn("caption", video)

    async def test_tipo_no_valido(self):
        with self.assertRaises(exceptions.UnsupportedArgumentType):
            await modulo(AltAminoExtrasModule).send_view_once("c1", "no son bytes")  # type: ignore[arg-type]

    async def test_abrir_y_previsualizar(self):
        m = modulo(AltAminoExtrasModule, {"media": "aGk=", "mimeType": "image/png"})
        await m.open_view_once("v1")
        await m.preview_view_once("v1")
        abrir, ver = m.req.llamadas
        self.assertEqual(abrir, ("POST", "/x123/s/chat/view-once/v1/open", {}))
        self.assertEqual(ver[:2], ("GET", "/x123/s/chat/view-once/v1/preview"))


class PruebasCheckInDeTodas(unittest.IsolatedAsyncioTestCase):
    async def test_una_peticion_global(self):
        m = modulo(GlobalCommunitiesModule, {"checkInCount": 2, "alreadyCheckedInCount": 0})
        respuesta = await m.check_in_all(-300)
        self.assertEqual(respuesta["checkInCount"], 2)
        metodo, ruta, datos = m.req.llamadas[0]
        self.assertEqual((metodo, ruta, datos["timezone"]), ("POST", "/g/s/check-in/all", -300))


class PruebasRutasDeLaApp(unittest.TestCase):
    def test_zarpa_usa_las_rutas_de_la_app(self):
        de_la_app = cobertura.leer_lista(cobertura.DE_LA_APP)
        self.assertIn(("POST", "/g/s/check-in/all"), de_la_app)
        patrones = cobertura.rutas_de_zarpa()
        faltan = sorted(r for m, r in de_la_app if not cobertura.cubierta(r, patrones))
        self.assertEqual(faltan, [])


class PruebasRolesCosmeticosSincrono(unittest.TestCase):
    def test_las_mismas_rutas(self):
        from zarpa.api._sync.sub.extras import AltAminoExtrasModule as Sincrono

        class Peticiones:
            llamadas = []

            def make_request(self, metodo, ruta, datos=None, **opciones):
                self.llamadas.append((metodo, ruta, datos))
                return type("R", (), {"json": lambda self: {"roleList": [{"roleId": "r1"}]}})()
        m = object.__new__(Sincrono)
        m.comId, m.req = 123, Peticiones()
        self.assertEqual(m.get_cosmetic_roles(), [{"roleId": "r1"}])
        m.create_cosmetic_role("Vino", ["#722F37"])
        m.edit_cosmetic_role("r1", "Vino", ["#722F37"], 5)
        m.delete_cosmetic_role("r1")
        m.set_member_cosmetic_roles("u1", ["r1"])
        with self.assertRaises(exceptions.WrongType):
            m.set_member_cosmetic_roles("u1", ["r"] * 6)
        self.assertEqual([r for _, r, _ in m.req.llamadas], ["/x123/s/cosmetic-role", "/x123/s/cosmetic-role", "/x123/s/cosmetic-role/r1",
                                                             "/x123/s/cosmetic-role/r1", "/x123/s/user-profile/u1/cosmetic-role"])
