import tempfile
import unittest
from pathlib import Path

from herramientas.versionar_recursos_web import versionar_recursos


class PruebasRecursosWeb(unittest.TestCase):
	def setUp(self):
		self.temporal = tempfile.TemporaryDirectory()
		self.addCleanup(self.temporal.cleanup)
		self.site = Path(self.temporal.name)
		self._crear_idioma(self.site, "zarpa", "es")
		self._crear_idioma(self.site / "en", "zarpa/en", "en")
		(self.site / "en/clientes").mkdir()
		(self.site / "en/clientes/index.html").write_text(
			'<link href="../estilo/zarpa.css"><img src="../imagenes/zarpa.svg">',
			encoding="utf-8",
		)

	def _crear_idioma(self, raiz, ruta, lengua):
		for carpeta in ("assets/javascripts/workers", "estilo", "imagenes", "search"):
			(raiz / carpeta).mkdir(parents=True, exist_ok=True)
		(raiz / "assets/main.css").write_text(f"body {{ color: {lengua}; }}", encoding="utf-8")
		(raiz / "assets/javascripts/workers/search.js").write_text("", encoding="utf-8")
		(raiz / "assets/javascripts/bundle.js").write_text(
			'new URL("search/search_index.json", base)', encoding="utf-8"
		)
		(raiz / "estilo/zarpa.css").write_text("body {}", encoding="utf-8")
		(raiz / "imagenes/zarpa.svg").write_text("<svg/>", encoding="utf-8")
		(raiz / "search/search_index.json").write_text(lengua, encoding="utf-8")
		(raiz / "index.html").write_text(
			f'<link rel="canonical" href="https://mihzuk.github.io/{ruta}/">'
			'<link href="assets/main.css"><img src="imagenes/zarpa.svg">'
			'<script id="__config">{"search": "assets/javascripts/workers/search.js"}</script>',
			encoding="utf-8",
		)

	def test_versiona_recursos_y_rutas_de_las_dos_lenguas(self):
		versionar_recursos(self.site, "a1b2c3d4")
		raiz = self.site / "index.html"
		ingles = self.site / "en/index.html"
		pagina_ingles = self.site / "en/clientes/index.html"
		texto_raiz = raiz.read_text(encoding="utf-8")

		self.assertIn('/zarpa/zarpa-recursos/a1b2c3d4/assets/main.css', texto_raiz)
		self.assertIn('/zarpa/zarpa-recursos/a1b2c3d4/imagenes/zarpa.svg', texto_raiz)
		self.assertIn(
			'"search": "/zarpa/zarpa-recursos/a1b2c3d4/assets/javascripts/workers/search.js"',
			texto_raiz,
		)
		self.assertIn(
			'/zarpa/en/zarpa-recursos/a1b2c3d4/estilo/zarpa.css',
			pagina_ingles.read_text(encoding="utf-8"),
		)
		self.assertIn(
			'"search": "/zarpa/en/zarpa-recursos/a1b2c3d4/assets/javascripts/workers/search.js"',
			ingles.read_text(encoding="utf-8"),
		)
		self.assertIn(
			'/zarpa/zarpa-recursos/a1b2c3d4/search/search_index.json',
			(self.site / "zarpa-recursos/a1b2c3d4/assets/javascripts/bundle.js").read_text(encoding="utf-8"),
		)
		self.assertIn(
			'/zarpa/en/zarpa-recursos/a1b2c3d4/search/search_index.json',
			(self.site / "en/zarpa-recursos/a1b2c3d4/assets/javascripts/bundle.js").read_text(encoding="utf-8"),
		)
		self.assertEqual(
			(self.site / "en/zarpa-recursos/a1b2c3d4/search/search_index.json").read_text(encoding="utf-8"),
			"en",
		)

	def test_rechaza_versiones_que_podrian_salir_de_la_ruta(self):
		with self.assertRaises(ValueError):
			versionar_recursos(self.site, "../fuera")

	def test_exige_una_portada_con_url_canonica(self):
		(self.site / "index.html").write_text("<html></html>", encoding="utf-8")
		with self.assertRaises(ValueError):
			versionar_recursos(self.site, "a1b2c3d4")

	def test_falla_si_el_formato_generado_ya_no_tiene_rutas_de_busqueda(self):
		(self.site / "index.html").write_text(
			'<link rel="canonical" href="https://mihzuk.github.io/zarpa/">',
			encoding="utf-8",
		)
		(self.site / "assets/javascripts/bundle.js").write_text("sin rutas de búsqueda", encoding="utf-8")
		with self.assertRaisesRegex(ValueError, "worker de búsqueda"):
			versionar_recursos(self.site, "a1b2c3d4")

	def test_falla_si_javascript_deja_de_cargar_el_indice_de_busqueda(self):
		(self.site / "assets/javascripts/bundle.js").write_text("sin ruta del índice", encoding="utf-8")
		with self.assertRaisesRegex(ValueError, "índice de búsqueda"):
			versionar_recursos(self.site, "a1b2c3d4")


if __name__ == "__main__":
	unittest.main()
