"""Los ejemplos se cargan sin errores (sin iniciar sesión) y su lógica funciona."""

import importlib.util
import os
import unittest
from pathlib import Path
from unittest import mock

EJEMPLOS = Path(__file__).resolve().parent.parent / "ejemplos"


def cargar(nombre):
    especificacion = importlib.util.spec_from_file_location(f"ejemplo_{nombre}", EJEMPLOS / f"{nombre}.py")
    modulo = importlib.util.module_from_spec(especificacion)
    with mock.patch.dict(os.environ, {"ZARPA_DEVICE_ID": "19" + "0" * 80, "ANARCHY_BOT_TOKEN": "anb_prueba"}):
        especificacion.loader.exec_module(modulo)
    return modulo


class PruebasEjemplos(unittest.TestCase):
    def test_todos_se_cargan(self):
        archivos = sorted(EJEMPLOS.glob("*.py"))
        self.assertGreaterEqual(len(archivos), 8)
        for archivo in archivos:
            with self.subTest(archivo.name):
                modulo = cargar(archivo.stem)
                self.assertTrue(callable(modulo.main))

    def test_moderacion(self):
        moderacion = cargar("moderacion")
        self.assertEqual(moderacion.motivo("esto es SPAM"), "lenguaje no permitido")
        self.assertEqual(moderacion.motivo("mirad www.ejemplo.com"), "enlaces sin permiso")
        self.assertIsNone(moderacion.motivo("hola a todos"))
        self.assertIsNone(moderacion.motivo("antispam"))  #palabras enteras

    def test_anarchy(self):
        votacion = cargar("anarchy_votacion")
        self.assertEqual(set(votacion.bot._commands), {"ping", "votar", "cerrar"})
        self.assertTrue(votacion.bot._commands["cerrar"].staff_only)
        self.assertEqual(set(votacion.bot._handlers), {"interaction", "thread.added"})



class PruebasVivo(unittest.TestCase):
    def test_sin_credenciales_no_hace_nada(self):
        import sys
        sys.path.insert(0, str(EJEMPLOS.parent / "herramientas" / "vivo"))
        import comprobar
        with mock.patch.dict(os.environ, {}, clear=True), mock.patch("builtins.print") as imprimir, \
                mock.patch.object(comprobar, "comprobar") as en_vivo:
            self.assertEqual(comprobar.main([]), 2)
        en_vivo.assert_not_called()
        self.assertIn("ZARPA_CORREO", imprimir.call_args[0][0])


if __name__ == "__main__":
    unittest.main()
