"""herramientas/griffe_es.py: la descripción en español de cada función de la referencia, sacada de
docs/funciones.md, y las listas de los docstrings separadas (sin red ni dependencias de la web)."""

import inspect
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "herramientas"))

import griffe_es  # noqa: E402

from zarpa.ws._async.actions import SocketActions  # noqa: E402

GUIA = """
## Cuenta (Cliente)

| Función | Qué hace |
|---|---|
| `follow` / `unfollow` | Seguir o dejar de seguir a alguien (global). |
| `login` | Inicia sesión. Ver [Empezar](empezar.md#el-device-id). |

## Usuarios (Comunidad)

| Función | Qué hace |
|---|---|
| `follow` | Seguir a alguien en la comunidad. |

## Listas largas

| `paginate` | No es una función de la API. |

## Websocket

| Función | Qué hace |
|---|---|
| `typing` / `stop_typing` | Mostrar «escribiendo...». |
"""


class PruebasDescripciones(unittest.TestCase):
    def setUp(self):
        self.textos = griffe_es.descripciones(GUIA)

    def test_cada_nombre_de_la_fila_lleva_su_texto(self):
        self.assertEqual(self.textos[("cliente", "unfollow")], "Seguir o dejar de seguir a alguien (global).")
        self.assertEqual(self.textos[("ws", "stop_typing")], "Mostrar «escribiendo...».")

    def test_el_mismo_nombre_en_cada_ambito(self):
        self.assertEqual(self.textos[("cliente", "follow")], "Seguir o dejar de seguir a alguien (global).")
        self.assertEqual(self.textos[("comunidad", "follow")], "Seguir a alguien en la comunidad.")

    def test_quita_los_enlaces(self):
        self.assertEqual(self.textos[("cliente", "login")], "Inicia sesión. Ver Empezar.")

    def test_salta_las_secciones_sin_ambito(self):
        self.assertNotIn(("cliente", "paginate"), self.textos)
        self.assertNotIn(("ws", "paginate"), self.textos)

    def test_ambito_de_ruta(self):
        self.assertEqual(griffe_es.ambito_de_ruta("zarpa.ws._async.actions.SocketActions.typing"), "ws")
        self.assertEqual(griffe_es.ambito_de_ruta("zarpa.api._async.sub.blogs.CommunityBlogsModule.tip_blog"), "comunidad")
        self.assertEqual(griffe_es.ambito_de_ruta("zarpa.api._async.users.UsersModule.follow"), "cliente")

    def test_con_entradilla(self):
        self.assertEqual(griffe_es.con_entradilla("Send coins.", "Dar monedas."), "Dar monedas.\n{: .zarpa-es }\n\nSend coins.")
        self.assertEqual(griffe_es.con_entradilla(None, "Dar monedas."), "Dar monedas.\n{: .zarpa-es }")


class PruebasListas(unittest.TestCase):
    def test_separa_la_lista_de_su_titulo(self):
        texto = "Send it.\n\n**Parameters**\n- chatId : ID.\n- comId : ID."
        self.assertEqual(griffe_es.separar_listas(texto), "Send it.\n\n**Parameters**\n\n- chatId : ID.\n- comId : ID.")

    def test_no_toca_las_listas_ya_separadas_ni_sus_lineas(self):
        texto = "**Parameters**\n\n- videos : list of (id, title), or\n  (id, title, duration)\n- index : the video"
        self.assertEqual(griffe_es.separar_listas(texto), texto)

    def test_no_separa_las_sublistas(self):
        texto = "- time :\n\t- 1 is 1 hour\n\t- 2 is 3 hours"
        self.assertEqual(griffe_es.separar_listas(texto), texto)


class PruebasGuiaCompleta(unittest.TestCase):
    """Cada función pública lleva su descripción en español en la referencia."""

    def test_cada_accion_del_websocket_tiene_descripcion(self):
        textos = griffe_es.descripciones((RAIZ / "docs" / "funciones.md").read_text(encoding="utf-8"))
        acciones = {n for n, _ in inspect.getmembers(SocketActions, inspect.isfunction) if not n.startswith("_")}
        faltan = sorted(n for n in acciones if ("ws", n) not in textos)
        self.assertEqual(faltan, [], "Añade estas acciones a la sección Websocket de docs/funciones.md")

    def test_las_preguntas_existen_en_las_dos_lenguas(self):
        self.assertTrue((RAIZ / "docs" / "preguntas.md").exists())
        self.assertTrue((RAIZ / "docs" / "en" / "preguntas.md").exists())


if __name__ == "__main__":
    unittest.main()
