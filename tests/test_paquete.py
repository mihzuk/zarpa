"""El paquete en sí: lo que se puede importar y que importarlo no sale a la red."""

import subprocess
import sys
import unittest
from importlib.metadata import version

import zarpa


class PruebasPaquete(unittest.TestCase):
    def test_version_del_paquete_instalado(self):
        self.assertEqual(zarpa.__version__, version("zarpa"))

    def test_lo_publico(self):
        for nombre in ("Client", "SubClient", "AsyncClient", "AsyncSubClient", "exceptions", "args",
                       "respObject", "set_log_level", "enable_file_logging", "disable_file_logging", "paginate", "paginate_sync", "Page"):
            self.assertTrue(hasattr(zarpa, nombre), nombre)

    def test_importar_no_sale_a_la_red(self):
        #con la red cortada, importar tiene que funcionar igual y sin intentar conectar
        codigo = (
            "import socket\n"
            "def corta(*a, **k): raise SystemExit('intentó conectar al importar')\n"
            "socket.socket.connect = corta\n"
            "socket.create_connection = corta\n"
            "import zarpa\n"
        )
        resultado = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True)
        self.assertEqual(resultado.returncode, 0, resultado.stderr or resultado.stdout)


if __name__ == "__main__":
    unittest.main()
