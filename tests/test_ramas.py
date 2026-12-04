"""Las ramas de la API que no pasaban por ninguna prueba, en asíncrono y en síncrono a la vez: con o
sin un parámetro opcional, cada tipo de objeto de las acciones de staff y los tipos que no valen."""

import io
import unittest

from tests.ayudantes import ambos, hacer
from zarpa.api._async.altteam import AltTeamModule
from zarpa.api._async.auth import AuthModule
from zarpa.api._async.chats import GlobalChatsModule
from zarpa.api._async.sub.adm import CommunityAdminModule
from zarpa.api._async.sub.altacm import AltACMModule
from zarpa.api._async.sub.blogs import CommunityBlogsModule
from zarpa.api._async.sub.chats import CommunityChatsModule
from zarpa.api._async.sub.extras import AltAminoExtrasModule
from zarpa.api._async.sub.users import CommunityUsersModule
from zarpa.utils import exceptions


class Archivo(io.BytesIO):
    """Un archivo abierto en binario, con su nombre (como open(..., "rb"))."""

    def __init__(self, datos, nombre):
        super().__init__(datos)
        self.name = nombre


class PruebasCuenta(unittest.TestCase):
    def test_telegram_con_amino_id(self):
        for m in ambos(AltTeamModule, {}):
            hacer(m.link_telegram(5, aminoId="bigotes"))
            hacer(m.unlink_telegram(aminoId="bigotes"))
            vincular, desvincular = m.req.llamadas
            self.assertEqual(vincular[2], {"telegramId": 5, "aminoId": "bigotes"})
            self.assertEqual(desvincular[2], {"aminoId": "bigotes"})

    def preparar(self, respuesta):
        modulos = ambos(AuthModule, respuesta)
        for m in modulos:
            m.req.sid = None
            m.req.deviceId = "dispositivo"
            m.eventos = []

            async def conectar(eventos=m.eventos):
                eventos.append("conectar")

            async def desconectar(eventos=m.eventos):
                eventos.append("desconectar")
            if m is modulos[0]:
                m.ws_connect, m.ws_disconnect = conectar, desconectar
            else:
                m.ws_connect = lambda eventos=m.eventos: eventos.append("conectar")
                m.ws_disconnect = lambda eventos=m.eventos: eventos.append("desconectar")
        return modulos

    def test_entrar_y_salir(self):
        for m in self.preparar({"sid": "s1", "auid": "u1", "account": {"uid": "u1"}}):
            yo = hacer(m.login("a@b.c", "clave"))
            self.assertEqual((yo.sid, m.req.sid), ("s1", "s1"))
            salida = hacer(m.logout())
            self.assertIsNone(m.req.sid)
            self.assertEqual(salida["sid"], "s1")
            self.assertEqual(m.eventos, ["conectar", "desconectar"])

    def test_sesion_invalida_en_sincrono(self):
        _, sincrono = self.preparar({})

        def falla(*a, **k):
            raise exceptions.InvalidSession("Session is invalid.")
        sincrono.req.make_request = falla
        with self.assertRaises(exceptions.InvalidSession):
            sincrono.login_sid("caducado", "u1")
        self.assertIsNone(sincrono.req.sid)


class PruebasMensajes(unittest.TestCase):
    def test_menciones_y_notas_de_voz(self):
        for clase, ruta in ((GlobalChatsModule, "/g/s/chat/thread/c1/message"),
                            (CommunityChatsModule, "/x123/s/chat/thread/c1/message")):
            for m in ambos(clase, {"message": {}}):
                hacer(m.send_message("c1", "hola", mentionUserIds=["u1", "u2"]))
                hacer(m.send_media("c1", Archivo(b"aac", "nota.aac"), fileType="audio/aac"))
                (_, r, texto), (_, _, voz) = m.req.llamadas
                self.assertEqual(r, ruta)
                self.assertEqual(texto["extensions"], {"mentionedArray": [{"uid": "u1"}, {"uid": "u2"}]})
                self.assertEqual((voz["type"], voz["mediaType"]), (2, 110))

    def test_borrar_como_staff(self):
        for m in ambos(CommunityChatsModule, {}):
            hacer(m.delete_message("c1", "m1", asStaff=True, reason="spam"))
            metodo, ruta, datos = m.req.llamadas[0]
            self.assertEqual((metodo, ruta), ("POST", "/x123/s/chat/thread/c1/message/m1/admin"))
            self.assertEqual((datos["adminOpName"], datos["adminOpNote"]), (102, {"content": "spam"}))


class PruebasStaff(unittest.TestCase):
    def test_historial_de_un_objeto(self):
        for m in ambos(CommunityAdminModule, {"adminLogList": []}):
            hacer(m.moderation_history(userId="u1", size=5))
            self.assertIn("objectId=u1&objectType=0", m.req.llamadas[0][1])

    def test_destacar_cada_tipo(self):
        for m in ambos(CommunityAdminModule, {}):
            hacer(m.feature(userId="u1"))
            hacer(m.feature(wikiId="w1"))
            hacer(m.feature(chatId="c1", days=2))
            rutas = [(r, d["adminOpValue"]["featuredType"]) for _, r, d in m.req.llamadas]
            self.assertEqual(rutas, [("/x123/s/user-profile/u1/admin", 4), ("/x123/s/item/w1/admin", 1),
                                     ("/x123/s/chat/thread/c1/admin", 5)])
            with self.assertRaises(exceptions.SpecifyType):
                hacer(m.feature())
            with self.assertRaises(exceptions.WrongType):
                hacer(m.feature(blogId="b1", days=7))

    def test_quitar_destacado_cada_tipo(self):
        for m in ambos(CommunityAdminModule, {}):
            for donde in ({"userId": "u1"}, {"wikiId": "w1"}, {"chatId": "c1"}):
                hacer(m.unfeature(**donde))
            self.assertEqual([r for _, r, _ in m.req.llamadas],
                             ["/x123/s/user-profile/u1/admin", "/x123/s/item/w1/admin", "/x123/s/chat/thread/c1/admin"])
            with self.assertRaises(exceptions.SpecifyType):
                hacer(m.unfeature())

    def test_ocultar_y_mostrar_cada_tipo(self):
        donde = ({"userId": "u1"}, {"quizId": "q1"}, {"wikiId": "w1"}, {"chatId": "c1"}, {"fileId": "f1"})
        rutas = ["/x123/s/user-profile/u1/admin", "/x123/s/blog/q1/admin", "/x123/s/item/w1/admin",
                 "/x123/s/chat/thread/c1/admin", "/x123/s/shared-folder/files/f1/admin"]
        for funcion, perfil in (("hide", 18), ("unhide", 19)):
            for m in ambos(CommunityAdminModule, {}):
                for objeto in donde:
                    hacer(getattr(m, funcion)(reason="prueba", **objeto))
                self.assertEqual([r for _, r, _ in m.req.llamadas], rutas)
                self.assertEqual(m.req.llamadas[0][2]["adminOpName"], perfil)  #a un perfil se le cambia la operación
                with self.assertRaises(exceptions.SpecifyType):
                    hacer(getattr(m, funcion)())


class PruebasArchivos(unittest.TestCase):
    def test_tema_desde_un_archivo_o_tipo_no_valido(self):
        for m in ambos(AltACMModule, {"mediaValue": "https://tema.zip"}):
            self.assertEqual(hacer(m.upload_theme_pack(io.BytesIO(b"PK"))).mediaValue, "https://tema.zip")
            self.assertEqual(m.req.llamadas[0][2], b"PK")
            with self.assertRaises(exceptions.UnsupportedArgumentType):
                hacer(m.upload_theme_pack("tema.zip"))

    def test_ver_una_vez_desde_un_archivo_y_nota_con_horas(self):
        for m in ambos(AltAminoExtrasModule, {}):
            hacer(m.send_view_once("c1", io.BytesIO(b"x")))
            hacer(m.set_profile_note("Hola", hours=3))
            self.assertEqual(m.req.llamadas[1][2], {"note": {"text": "Hola", "border": "none", "hours": 3}})
            with self.assertRaises(exceptions.UnsupportedArgumentType):
                hacer(m.send_view_once("c1", 5))


class PruebasUsuarios(unittest.TestCase):
    def test_seguir_a_varios_o_tipo_no_valido(self):
        for m in ambos(CommunityUsersModule, {}):
            self.assertEqual(len(hacer(m.follow(["u1", "u2"]))), 2)
            self.assertEqual([r for _, r, _ in m.req.llamadas], ["/x123/s/user-profile/u1/member", "/x123/s/user-profile/u2/member"])
            with self.assertRaises(exceptions.WrongType):
                hacer(m.follow(5))

    def test_fondo_del_perfil_conserva_lo_demas(self):
        fondo = [[100, "https://fondo.jpg", None]]
        perfil = {"userProfile": {"uid": "yo", "extensions": {"style": {"backgroundColor": "#111111", "backgroundMediaList": fondo}}}}
        for m in ambos(CommunityUsersModule, perfil):
            hacer(m.edit_profile(backgroundColor="#ECCA41"))
            hacer(m.edit_profile(backgroundImage="https://otro.jpg"))
            hacer(m.edit_profile(backgroundImage=""))
            estilos = [d["extensions"]["style"] for metodo, _, d in m.req.llamadas if metodo == "POST"]
            self.assertEqual(estilos, [{"backgroundColor": "#ECCA41", "backgroundMediaList": fondo},
                                       {"backgroundColor": "#111111", "backgroundMediaList": [[100, "https://otro.jpg", None]]},
                                       {"backgroundColor": "#111111"}])


class PruebasPublicar(unittest.TestCase):
    def test_blog_quiz_y_wiki(self):
        for m in ambos(CommunityBlogsModule, {"blog": {"blogId": "b1"}, "item": {"itemId": "w1"}}):
            hacer(m.post_blog("Título", "Texto", images=["https://a.jpg"]))
            quiz = hacer(m.create_quiz("Quiz", [{"title": "¿2+2?", "options": ["3", "4"], "correct": 1}]))
            wiki = hacer(m.create_wiki("Wiki", "Texto", props={"Tipo": "Bloque"}))
            self.assertEqual((quiz.blogId, wiki.wikiId), ("b1", "w1"))
            blog, preguntas, entrada = (d for _, _, d in m.req.llamadas)
            self.assertEqual(blog["mediaList"], [[100, "https://a.jpg", None]])
            self.assertEqual([o["isCorrect"] for o in preguntas["quizQuestionList"][0]["extensions"]["quizQuestionOptList"]], [False, True])
            self.assertEqual(entrada["extensions"]["props"], [{"title": "Tipo", "type": "text", "value": "Bloque"}])
