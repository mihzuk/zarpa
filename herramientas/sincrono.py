"""Genera la API síncrona (zarpa/api/_sync) a partir de la asíncrona (zarpa/api/_async).

Las dos hacen las mismas peticiones; solo cambia que una espera con await. Así no hay que
escribir cada función dos veces y las dos versiones no se separan. Uso:

    python herramientas/sincrono.py           #escribe zarpa/api/_sync
    python herramientas/sincrono.py --check   #falla si lo generado no está al día (lo usa el CI)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = RAIZ / "zarpa" / "api" / "_async"
DESTINO = RAIZ / "zarpa" / "api" / "_sync"

CABECERA = (
	"#GENERADO por herramientas/sincrono.py desde zarpa/api/_async/{ruta}: no lo edites a mano;\n"
	"#cambia el asíncrono y vuelve a generar.\n"
)

#en orden: primero las peticiones (con la respuesta envuelta), luego lo demás
CAMBIOS: list[tuple[str, str]] = [
	(r"\bawait\s*\(\s*await\s+self\.req\.make_async_request\(", "(self.req.make_request("),
	(r"\bawait\s+self\.req\.make_async_request\(", "self.req.make_request("),
	(r"\(await\s+(\w+)\.json\(\)\)", r"(\1.json())"),
	(r"\bawait\s+(\w+)\.json\(\)", r"\1.json()"),
	(r"\basync\s+def\s", "def "),
	(r"\bawait\s+", ""),
	(r"\bawait(?=\()", ""),
	(r"\bAsyncBaseClass\b", "SyncBaseClass"),
	(r"zarpa\.api\._async\b", "zarpa.api._sync"),
]


def convertir(codigo: str) -> str:
	for patron, cambio in CAMBIOS:
		codigo = re.sub(patron, cambio, codigo)
	return codigo


def generados() -> dict[Path, str]:
	salida: dict[Path, str] = {}
	for origen in sorted(ORIGEN.rglob("*.py")):
		ruta = origen.relative_to(ORIGEN)
		texto = convertir(origen.read_text(encoding="utf-8"))
		if origen.name != "__init__.py":
			texto = CABECERA.format(ruta=ruta.as_posix()) + texto
		salida[DESTINO / ruta] = texto
	return salida


def main() -> int:
	comprobar = "--check" in sys.argv
	distintos = []
	for destino, texto in generados().items():
		actual = destino.read_text(encoding="utf-8") if destino.exists() else None
		if actual == texto:
			continue
		distintos.append(destino.relative_to(RAIZ).as_posix())
		if not comprobar:
			destino.parent.mkdir(parents=True, exist_ok=True)
			destino.write_text(texto, encoding="utf-8", newline="\n")
	#lo que sobra en _sync (un módulo asíncrono que ya no existe)
	sobran = [p for p in DESTINO.rglob("*.py") if p not in generados()]
	for sobra in sobran:
		distintos.append(sobra.relative_to(RAIZ).as_posix())
		if not comprobar:
			sobra.unlink()
	if comprobar and distintos:
		print("La API síncrona no está al día; ejecuta python herramientas/sincrono.py:", *distintos, sep="\n  ")
		return 1
	if not comprobar:
		print("Generados:", len(distintos) or "nada que cambiar")
	return 0


if __name__ == "__main__":
	sys.exit(main())
