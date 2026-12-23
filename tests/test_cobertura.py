"""herramientas/cobertura.py: sacar las rutas del servidor y ver cuáles usa zarpa (sin red)."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "herramientas"))
import cobertura  # noqa: E402

ROUTER = '''
@blogs.get("/x{ndcId}/s/blog/{blogId}")
async def get_blog(): ...

@blogs.post(
    "/x{ndcId}/s/blog/{blogId}/vote"
)
@blogs.delete("/x{ndcId}/s/blog/{blogId}/vote")
async def vote(): ...

@groups.post("/x{ndcId}/s/user-group/{userGroupType}/{targetId}")
@team.get("/g/s/altteam/stats")
@kindred.get("/x{ndcId}/s/community/kindred")
'''


class PruebasCobertura(unittest.TestCase):
    def test_rutas_del_servidor(self):
        rutas = cobertura.rutas_del_servidor({"blogs.py": ROUTER})
        self.assertIn(("GET", "/x{}/s/blog/{}"), rutas)
        self.assertIn(("POST", "/x{}/s/blog/{}/vote"), rutas)
        self.assertIn(("DELETE", "/x{}/s/blog/{}/vote"), rutas)
        self.assertEqual(len(rutas), 6)

    def test_normalizar(self):
        self.assertEqual(cobertura.normalizar("/x{self.comId}/s/blog/{blogId}?start={start}&size=25"), "/x{}/s/blog/{}")

    def test_cubierta_en_los_dos_sentidos(self):
        zarpa = ["/x{}/s/blog/{}", "/x{}/s/{}/{}/admin", "/x{}/s/user-group/quick-access/{}"]
        self.assertTrue(cobertura.cubierta("/x{}/s/blog/{}", zarpa))
        self.assertTrue(cobertura.cubierta("/x{}/s/blog/{}/admin", zarpa))  #{} de zarpa: trozo fijo
        self.assertTrue(cobertura.cubierta("/x{}/s/user-group/{}/{}", zarpa))  #{} del servidor
        self.assertFalse(cobertura.cubierta("/x{}/s/blog/{}/vote", zarpa))

    def test_ignoradas_con_comodines(self):
        with tempfile.TemporaryDirectory() as carpeta:
            archivo = Path(carpeta) / "ignoradas.txt"
            archivo.write_text("#comentario\n* /g/s/altteam/*  #equipo\nGET /x{ndcId}/s/community/kindred  #vacío\n\n", encoding="utf-8")
            ignoradas = cobertura.leer_lista(archivo)
        self.assertTrue(cobertura.ignorada(("GET", "/g/s/altteam/stats"), ignoradas))
        self.assertTrue(cobertura.ignorada(("GET", "/x{}/s/community/kindred"), ignoradas))
        self.assertFalse(cobertura.ignorada(("POST", "/x{}/s/community/kindred"), ignoradas))
        self.assertEqual(cobertura.leer_lista(Path(carpeta) / "no-existe.txt"), set())

    def test_informe(self):
        servidor = cobertura.rutas_del_servidor({"blogs.py": ROUTER})
        ignoradas = {("*", "/g/s/altteam/*"), ("GET", "/x{}/s/community/kindred")}
        pendientes = {("POST", "/x{}/s/blog/{}/vote")}
        faltan, nuevas, hechas = cobertura.informe(servidor, ["/x{}/s/blog/{}"], ignoradas, pendientes)
        self.assertEqual(hechas, 1)
        self.assertEqual(faltan, [("DELETE", "/x{}/s/blog/{}/vote"), ("POST", "/x{}/s/blog/{}/vote"), ("POST", "/x{}/s/user-group/{}/{}")])
        self.assertEqual(nuevas, [("DELETE", "/x{}/s/blog/{}/vote"), ("POST", "/x{}/s/user-group/{}/{}")])

    def test_zarpa_usa_sus_rutas(self):
        rutas = cobertura.rutas_de_zarpa()
        self.assertIn("/x{}/s/blog/{}", rutas)
        self.assertIn("/g/s/blog/{}", rutas)  #las de comunidad también valen en global (get_global_client)
        self.assertGreater(len(rutas), 200)

    def test_rutas_dinamicas_thank(self):
        con_thank = '''
_KINDS = {
    "chat/thread": ("Chats", "hostId"),
    "blog": ("Blogs", "authorId"),
}
chats.add_api_route(
    f"{_prefix}{_kind}/{{objectId}}/{_scope}/tipped-users/{{tipper}}/thank",
    _thank_route,
    methods=["POST"],
)
'''
        rutas = cobertura.rutas_del_servidor({"chats.py": con_thank})
        self.assertIn(("POST", "/x{}/s/chat/thread/{}/tipping/tipped-users/{}/thank"), rutas)
        self.assertIn(("POST", "/g/s/blog/{}/g-tipping/tipped-users/{}/thank"), rutas)
        self.assertEqual(len(rutas), 8)
        sin_kinds = '''
chats.add_api_route(
    f"{_prefix}{_kind}/{{objectId}}/{_scope}/tipped-users/{{tipper}}/thank",
    _thank_route,
    methods=["POST"],
)
'''
        self.assertEqual(cobertura.rutas_del_servidor({"chats.py": sin_kinds}), set())
