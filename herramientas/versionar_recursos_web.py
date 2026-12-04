"""Publica los recursos estáticos bajo una ruta nueva para cada versión."""
from __future__ import annotations

import os
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit

CARPETAS = ("assets", "estilo", "imagenes", "search")
CANONICA = re.compile(r'<link rel="canonical" href="([^"]+)"')
ATRIBUTO = re.compile(
	r'(?P<inicio>\b(?:href|src|poster)=["\'])(?P<url>[^"\']*)(?P<fin>["\'])',
	re.IGNORECASE,
)
RECURSO = re.compile(
	r"(?P<rel>(?:(?:\.\./)|(?:\./)|/)*)(?P<carpeta>assets|estilo|imagenes|search)/"
	r"(?P<archivo>[^?#]*)(?P<sufijo>[?#].*)?",
)
BUSQUEDA_CONFIG = re.compile(r'(?P<inicio>"search"\s*:\s*")assets/')
BUSQUEDA_INDICE = re.compile(r'(["\'])search/search_index\.(json|js)\1')


def versionar_recursos(site_dir: Path, version: str) -> None:
	"""Copia y reescribe los recursos de MkDocs para evitar redirecciones obsoletas del CDN."""
	if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", version):
		raise ValueError("La versión solo puede contener letras, números, puntos, guiones y guiones bajos.")

	raices = [site_dir]
	ingles = site_dir / "en"
	if (ingles / "index.html").is_file():
		raices.append(ingles)
	for raiz in raices:
		_versionar_recursos_de_idioma(raiz, version)


def _versionar_recursos_de_idioma(site_dir: Path, version: str) -> None:
	indice = site_dir / "index.html"
	if not indice.is_file():
		raise FileNotFoundError(f"No se encontró la portada generada: {indice}")
	canonica = CANONICA.search(indice.read_text(encoding="utf-8"))
	if canonica is None:
		raise ValueError(f"La portada no contiene un enlace canónico: {indice}")

	ruta_base = urlsplit(canonica.group(1)).path
	if not ruta_base.startswith("/") or not ruta_base.endswith("/"):
		raise ValueError(f"La ruta base canónica debe empezar y terminar con /: {ruta_base}")

	prefijo = f"{ruta_base}zarpa-recursos/{version}/"
	destino = site_dir / "zarpa-recursos" / version
	destino.mkdir(parents=True, exist_ok=True)
	for carpeta in CARPETAS:
		origen = site_dir / carpeta
		if not origen.is_dir():
			raise FileNotFoundError(f"No se encontró el directorio de recursos: {origen}")
		shutil.copytree(origen, destino / carpeta, dirs_exist_ok=True)

	configuraciones_actualizadas = 0
	for archivo in site_dir.rglob("*.html"):
		if (site_dir / "en") in archivo.parents:
			continue
		texto = archivo.read_text(encoding="utf-8")
		texto = ATRIBUTO.sub(lambda m: _versionar_atributo(m, prefijo), texto)
		texto, cambios = BUSQUEDA_CONFIG.subn(lambda m: f'{m.group("inicio")}{prefijo}assets/', texto)
		configuraciones_actualizadas += cambios
		archivo.write_text(texto, encoding="utf-8", newline="\n")
	if not configuraciones_actualizadas:
		raise ValueError("No se encontró la ruta del worker de búsqueda en el HTML generado.")

	indices_actualizados = 0
	for archivo in (destino / "assets").rglob("*.js"):
		texto = archivo.read_text(encoding="utf-8")
		texto, cambios = BUSQUEDA_INDICE.subn(
			lambda m: f'{m.group(1)}{prefijo}search/search_index.{m.group(2)}{m.group(1)}',
			texto,
		)
		indices_actualizados += cambios
		archivo.write_text(texto, encoding="utf-8", newline="\n")
	if not indices_actualizados:
		raise ValueError("No se encontró la ruta del índice de búsqueda en JavaScript.")


def _versionar_atributo(m: re.Match[str], prefijo: str) -> str:
	url = m.group("url")
	recurso = RECURSO.fullmatch(url)
	if recurso is None:
		return m.string[m.start():m.end()]
	return (
		f'{m.group("inicio")}{prefijo}{recurso.group("carpeta")}/'
		f'{recurso.group("archivo")}{recurso.group("sufijo") or ""}{m.group("fin")}'
	)


def main() -> None:
	site_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("site")
	version = os.environ.get("GITHUB_SHA", "local")[:12]
	versionar_recursos(site_dir, version)


if __name__ == "__main__":
	main()
