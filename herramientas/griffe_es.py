"""Extensión de griffe para la web en español.

La referencia sale de los docstrings, que están en inglés. Esta extensión pone delante de cada
función la descripción en español que tiene en docs/funciones.md (la misma tabla que se lee en
GitHub), para que se entienda sin saber inglés y para que el buscador la encuentre con palabras en
español («donar» lleva a tip_blog). En la web en inglés no la pone: herramientas/web.py dice el
idioma en ZARPA_WEB_LENGUA.

En las dos lenguas separa las listas de los docstrings (**Parameters** seguido de «- ...») con una
línea en blanco: sin ella, Markdown las juntaba en un solo párrafo.
"""
from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

try:
	import griffe
except ImportError:  #las pruebas usan las funciones de abajo sin las dependencias de la web
	griffe = None

GUIA = Path(__file__).resolve().parent.parent / "docs" / "funciones.md"

#el ámbito de cada sección de la guía, por su título
AMBITOS = (("(Cliente)", "cliente"), ("(Comunidad", "comunidad"), ("Websocket", "ws"))


def ambito_de_titulo(titulo: str) -> str | None:
	for marca, ambito in AMBITOS:
		if marca in titulo:
			return ambito
	return None


def limpiar(texto: str) -> str:
	"""El texto de la celda, sin enlaces (en la referencia apuntarían a otra carpeta)."""
	return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", texto).strip()


def descripciones(markdown: str) -> dict[tuple[str, str], str]:
	"""(ámbito, función) -> qué hace, de las tablas de la guía."""
	textos: dict[tuple[str, str], str] = {}
	ambito: str | None = None
	for linea in markdown.splitlines():
		if linea.startswith("## "):
			ambito = ambito_de_titulo(linea)
			continue
		if ambito is None or not linea.startswith("| `"):
			continue
		celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
		if len(celdas) < 2:
			continue
		for nombre in re.findall(r"`(\w+)`", celdas[0]):
			textos.setdefault((ambito, nombre), limpiar(celdas[1]))
	return textos


def separar_listas(texto: str) -> str:
	"""Una línea en blanco entre un título en negrita (o una frase) y la lista que va justo debajo."""
	return re.sub(r"^(?![ \t]*- )(\S.*)\n(?=[ \t]*- )", r"\1\n\n", texto, flags=re.MULTILINE)


def ambito_de_ruta(ruta: str) -> str:
	if ruta.startswith("zarpa.ws"):
		return "ws"
	return "comunidad" if ".sub." in ruta else "cliente"


def con_entradilla(docstring: str | None, texto: str) -> str:
	"""El docstring con la descripción en español delante, como un párrafo con su clase (attr_list)."""
	entradilla = f"{texto}\n{{: .zarpa-es }}"
	return f"{entradilla}\n\n{docstring}" if docstring else entradilla


if griffe is not None:
	class Espanol(griffe.Extension):
		def __init__(self) -> None:
			super().__init__()
			self.textos = descripciones(GUIA.read_text(encoding="utf-8"))

		def on_function_instance(self, *, func: griffe.Function, **kwargs: Any) -> None:
			if func.docstring is not None:
				func.docstring.value = separar_listas(func.docstring.value)
			if os.environ.get("ZARPA_WEB_LENGUA", "es") != "es" or func.name.startswith("_"):
				return
			texto = self.textos.get((ambito_de_ruta(func.path), func.name))
			if not texto:
				return
			valor = con_entradilla(func.docstring.value if func.docstring else None, texto)
			if func.docstring is None:
				func.docstring = griffe.Docstring(valor, parent=func)
			else:
				func.docstring.value = valor
