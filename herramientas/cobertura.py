"""Compara las rutas del servidor de AltAmino con las que usa zarpa.

Descarga el código del servidor (github.com/altamino/api), saca las rutas de los decoradores de
sus routers (solo lee texto: no ejecuta ni copia nada) y mira cuáles no usa ninguna función de
zarpa. Las que están en ``cobertura_ignoradas.txt`` (simulacros del servidor, rutas internas o de la
web) no cuentan; ``cobertura_pendientes.txt`` guarda las que faltan hoy, para que el CI avise solo
de las nuevas. ``cobertura_app.txt`` añade las rutas que usa la app de AltAmino y no están en el
código publicado del servidor (cosméticos, personajes, notas...): cuentan igual que las demás.

	python herramientas/cobertura.py                 #informe; sale con 1 si hay rutas nuevas
	python herramientas/cobertura.py --fuente DIR    #con un clon local de altamino/api
	python herramientas/cobertura.py --actualizar    #reescribe cobertura_pendientes.txt
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import tarfile
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
API = RAIZ / "zarpa" / "api" / "_async"
IGNORADAS = Path(__file__).resolve().parent / "cobertura_ignoradas.txt"
PENDIENTES = Path(__file__).resolve().parent / "cobertura_pendientes.txt"
DE_LA_APP = Path(__file__).resolve().parent / "cobertura_app.txt"
DESCARGA = "https://codeload.github.com/altamino/api/tar.gz/refs/heads/{rama}"

_DECORADOR = re.compile(r"@\w+\.(get|post|put|delete|patch)\(\s*\"([^\"]+)\"", re.S)
_THANK_KINDS = re.compile(r"_KINDS\s*=\s*\{(.*?)\}", re.S)
_THANK_KEY = re.compile(r'"([a-z/]+)"\s*:')
_THANK_ROUTE = re.compile(r"add_api_route\(\s*f\"\{_prefix\}\{_kind\}/\{\{objectId\}\}/\{_scope\}/tipped-users/\{\{tipper\}\}/thank\"", re.S)
_CADENA = re.compile(r"f?\"(/(?:g|x|altacm)[^\"]*)\"")
_LLAVES = re.compile(r"\{[^{}]*\}")


def normalizar(ruta: str) -> str:
	"""Una ruta sin consulta y con cada parámetro como {}."""
	return _LLAVES.sub("{}", ruta.split("?", 1)[0]).rstrip("/") or "/"


def _rutas_dinamicas_thank(texto: str) -> set[tuple[str, str]]:
	"""Detecta las rutas dinámicas de agradecimiento de propinas en routers/chats.py."""
	if not _THANK_ROUTE.search(texto):
		return set()
	bloque = _THANK_KINDS.search(texto)
	if not bloque:
		return set()
	salida = set()
	for tipo in _THANK_KEY.findall(bloque.group(1)):
		for ambito in ("tipping", "g-tipping"):
			for prefijo in ("/x{}/s/", "/g/s/"):
				salida.add(("POST", f"{prefijo}{tipo}/{{}}/{ambito}/tipped-users/{{}}/thank"))
	return salida


def rutas_del_servidor(archivos: dict[str, str]) -> set[tuple[str, str]]:
	"""(MÉTODO, ruta) de los routers del servidor, a partir del texto de cada archivo."""
	rutas = set()
	for texto in archivos.values():
		for metodo, ruta in _DECORADOR.findall(texto):
			rutas.add((metodo.upper(), normalizar(ruta)))
		rutas |= _rutas_dinamicas_thank(texto)
	return rutas


def _patron(ruta: str) -> re.Pattern[str]:
	return re.compile("^" + re.escape(ruta).replace(r"\{\}", "[^/]+") + "$")


def rutas_de_zarpa(carpeta: Path = API) -> list[str]:
	"""Las rutas que aparecen en el código asíncrono de zarpa, normalizadas."""
	rutas = set()
	for archivo in carpeta.rglob("*.py"):
		for ruta in _CADENA.findall(archivo.read_text(encoding="utf-8")):
			ruta = normalizar(ruta)
			rutas.add(ruta)
			if ruta.startswith("/x{}/s/"):
				#client.get_global_client() manda las del cliente de comunidad a /g/s
				rutas.add("/g/s/" + ruta[len("/x{}/s/"):])
	return sorted(rutas)


def cubierta(ruta: str, de_zarpa: list[str]) -> bool:
	"""Si alguna ruta de zarpa es esa: un {} de zarpa puede ser un parámetro o un trozo fijo
	(s/{objectType}/...), y un {} del servidor, un trozo que zarpa escribe fijo (quick-access)."""
	servidor = _patron(ruta)
	muestra = ruta.replace("{}", "P")
	return any(servidor.match(z.replace("{}", "P")) or _patron(z).match(muestra) for z in de_zarpa)


def leer_lista(archivo: Path) -> set[tuple[str, str]]:
	"""Líneas «MÉTODO /ruta  #motivo»; las vacías y los comentarios no cuentan. MÉTODO puede ser
	* (cualquiera) y la ruta puede acabar en * (todo lo que empiece así)."""
	if not archivo.exists():
		return set()
	salida = set()
	for linea in archivo.read_text(encoding="utf-8").splitlines():
		linea = linea.split("#", 1)[0].strip()
		if linea:
			metodo, ruta = linea.split(None, 1)
			ruta = ruta.strip()
			salida.add((metodo.upper(), ruta if ruta.endswith("*") else normalizar(ruta)))
	return salida


def ignorada(ruta: tuple[str, str], ignoradas: set[tuple[str, str]]) -> bool:
	metodo, camino = ruta
	for m, r in ignoradas:
		if m not in ("*", metodo):
			continue
		if r == camino or (r.endswith("*") and camino.startswith(r[:-1])):
			return True
	return False


def descargar(rama: str = "dev") -> dict[str, str]:
	"""Los routers del servidor, descargados de GitHub (sin escribir nada en disco)."""
	with urllib.request.urlopen(DESCARGA.format(rama=rama), timeout=60) as r:
		datos = r.read()
	archivos = {}
	with tarfile.open(fileobj=io.BytesIO(datos), mode="r:gz") as tar:
		for miembro in tar.getmembers():
			if miembro.isfile() and "/routers/" in miembro.name and miembro.name.endswith(".py"):
				f = tar.extractfile(miembro)
				if f:
					archivos[miembro.name] = f.read().decode("utf-8", "replace")
	return archivos


def local(carpeta: Path) -> dict[str, str]:
	return {str(p): p.read_text(encoding="utf-8") for p in (carpeta / "routers").rglob("*.py")}


def informe(servidor: set[tuple[str, str]], patrones: list[str], ignoradas: set[tuple[str, str]], pendientes: set[tuple[str, str]]) -> tuple[list[tuple[str, str]], list[tuple[str, str]], int]:
	"""(faltan, nuevas, cubiertas): las que zarpa no usa, las que además no estaban en pendientes."""
	cuentan = sorted(r for r in servidor if not ignorada(r, ignoradas))
	faltan = [r for r in cuentan if not cubierta(r[1], patrones)]
	nuevas = [r for r in faltan if r not in pendientes]
	return faltan, nuevas, len(cuentan) - len(faltan)


def main(argv: list[str] | None = None) -> int:
	analizador = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	analizador.add_argument("--fuente", type=Path, help="un clon local de altamino/api")
	analizador.add_argument("--rama", default="dev")
	analizador.add_argument("--actualizar", action="store_true", help="reescribir cobertura_pendientes.txt")
	args = analizador.parse_args(argv)

	servidor = rutas_del_servidor(local(args.fuente) if args.fuente else descargar(args.rama)) | leer_lista(DE_LA_APP)
	faltan, nuevas, hechas = informe(servidor, rutas_de_zarpa(), leer_lista(IGNORADAS), leer_lista(PENDIENTES))
	total = hechas + len(faltan)
	print(f"Rutas del servidor: {len(servidor)} ({len(servidor) - total} ignoradas)")
	print(f"Cubiertas por zarpa: {hechas} de {total} ({100 * hechas / max(total, 1):.1f} %)")
	if args.actualizar:
		PENDIENTES.write_text(
			"#Rutas del servidor que zarpa aún no usa (las escribe herramientas/cobertura.py --actualizar)\n"
			+ "".join(f"{m} {r}\n" for m, r in faltan), encoding="utf-8", newline="\n")
		print(f"Pendientes guardadas: {len(faltan)}")
		return 0
	quitadas = leer_lista(PENDIENTES) - set(faltan)
	if quitadas:
		print(f"Ya cubiertas o desaparecidas (se pueden quitar de pendientes): {len(quitadas)}")
	if nuevas:
		print(f"Rutas NUEVAS en el servidor que zarpa no usa: {len(nuevas)}")
		for m, r in nuevas:
			print(f"  {m} {r}")
		return 1
	print("Sin rutas nuevas.")
	return 0


if __name__ == "__main__":
	sys.exit(main())
