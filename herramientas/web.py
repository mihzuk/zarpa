"""El hook de MkDocs que convierte docs/ en la web (https://mihzuk.github.io/zarpa/).

Las páginas de docs/ (en español) y de docs/en/ (en inglés) están escritas para leerse en GitHub.
Para la web:
- se quita la cabecera (logo y ruta) y el pie (anterior · índice · siguiente) de cada página: la
  web ya tiene su menú;
- los avisos de GitHub (> [!NOTE], > [!WARNING]...) pasan a cajas de Material;
- los enlaces a lo que no está en docs/ (ejemplos, README, CHANGELOG...) van a GitHub;
- la portada (README.md) se convierte en una página de inicio: cabecera grande, tarjetas en vez
  de tablas y un vistazo al código;
- la referencia de funciones se genera desde el código, con mkdocstrings.

mkdocs.yml construye la web en español y mkdocs.en.yml, la inglesa (en /en/).
"""
from __future__ import annotations

import html
import re
from pathlib import Path

from mkdocs.structure.files import File, Files

GITHUB = "https://github.com/mihzuk/zarpa/blob/main/"
CARPETA_GITHUB = "https://github.com/mihzuk/zarpa/tree/main/"

#aviso de GitHub -> tipo de caja de Material
AVISOS = {"NOTE": "note", "TIP": "tip", "IMPORTANT": "info", "WARNING": "warning", "CAUTION": "danger"}

#las páginas de la referencia: (archivo, módulos o clases)
OBJETOS = {
	"cuenta": ["zarpa.api._async.auth", "zarpa.api._async.users", "zarpa.api._async.communities",
	           "zarpa.api._async.chats", "zarpa.api._async.altteam"],
	"comunidad": ["zarpa.api._async.sub.chats", "zarpa.api._async.sub.blogs", "zarpa.api._async.sub.users",
	              "zarpa.api._async.sub.community", "zarpa.api._async.sub.extras", "zarpa.api._async.sub.adm",
	              "zarpa.api._async.sub.altacm"],
	"tiempo-real": ["zarpa.ws._async.actions.SocketActions", "zarpa.objects.args.ws_event_types"],
	"objetos": ["zarpa.objects.resp.base_object", "zarpa.objects.resp.user", "zarpa.objects.resp.chat",
	            "zarpa.objects.resp.blogs", "zarpa.objects.resp.comments", "zarpa.objects.resp.communities",
	            "zarpa.objects.resp.account", "zarpa.objects.resp.auth", "zarpa.objects.resp.event",
	            "zarpa.objects.resp.extras", "zarpa.objects.resp.from_code", "zarpa.objects.resp.media",
	            "zarpa.objects.resp.store"],
	"argumentos": ["zarpa.objects.args"],
	"excepciones": ["zarpa.utils.exceptions"],
}

#el bot más corto, para la portada (el mismo de primer-bot.md, recortado)
CODIGO = '''```python
import asyncio, os
from zarpa import AsyncClient

client = AsyncClient(deviceId=os.environ["ZARPA_DEVICE_ID"])


@client.command(["{comando}"])
async def {funcion}(event):
    nick = event.message.author.nickname
    await event.sub_client.send_message(event.message.chatId, f"{saludo}")


async def main():
    await client.login(os.environ["ZARPA_CORREO"], os.environ["ZARPA_CLAVE"])
    await client.socket_wait()

asyncio.run(main())
```'''

TEXTOS = {
	"es": {
		"avisos": {"note": "Nota", "tip": "Consejo", "info": "Importante", "warning": "Atención", "danger": "Cuidado"},
		"aviso_referencia": (
			"!!! info \"Generada desde el código\"\n"
			"    Esta página sale de las explicaciones que lleva cada función en el código (en inglés).\n"
			"    Las que dicen *tested live* se han probado contra AltAmino; las demás dicen por qué no.\n"
			"    La versión síncrona (`Client`, `SubClient`) tiene las mismas funciones, sin `await`.\n\n"
		),
		"referencia": ("Referencia", "Todas las funciones, objetos y errores de zarpa, generados desde el código.",
		               "Página", "Qué hay"),
		"paginas": {
			"cuenta": ("Cliente de la cuenta",
			           "Lo que hace `AsyncClient` con la cuenta: iniciar sesión, tu perfil global, tus comunidades y "
			           "tus chats globales."),
			"comunidad": ("Cliente de una comunidad",
			              "Lo que hace el cliente de una comunidad (`client.get_community_client(com_id)`): chats, "
			              "blogs, miembros, moderación y lo nuevo de la app de AltAmino."),
			"tiempo-real": ("Tiempo real",
			                "Las acciones del websocket (escribiendo, en línea, salas en directo) y los nombres de "
			                "los eventos que se escuchan con `@client.event(...)`."),
			"objetos": ("Objetos",
			            "Lo que devuelven las funciones. Cada objeto se lee también como el diccionario del que "
			            "sale (`blog[\"title\"]`), y la respuesta entera está en `.data`."),
			"argumentos": ("Argumentos",
			               "Las constantes de `zarpa.objects.args` (también `from zarpa import args`): tipos de "
			               "mensaje, de chat, de ranking, días para destacar..."),
			"excepciones": ("Excepciones",
			                "Los errores que lanza zarpa, cada uno con el código de AltAmino que lo provoca. La guía "
			                "de [Errores](../errores.md) explica cómo capturarlos."),
		},
		"portada": {
			"titulo": "Bots de AltAmino en Python",
			"etiqueta": "Librería de Python para AltAmino",
			"h1": "Bots de AltAmino que <span>hablan, escuchan y moderan</span>",
			"entrada": ("zarpa inicia sesión, firma las peticiones y mantiene el websocket abierto. "
			            "Tu bot solo tiene que decir qué hacer."),
			"empezar": "Tu primer bot en 5 minutos",
			"referencia": "Ver todas las funciones",
			"vistazo": "Un bot que contesta, en 15 líneas",
			"saludo": "¡Hola, {nick}!",
			"comando": "!hola",
			"funcion": "hola",
			"secciones": ("Por dónde empezar", "Ejemplos"),
		},
	},
	"en": {
		"avisos": {"note": "Note", "tip": "Tip", "info": "Important", "warning": "Warning", "danger": "Caution"},
		"aviso_referencia": (
			"!!! info \"Generated from the code\"\n"
			"    This page comes from the docstrings in the code.\n"
			"    The ones that say *tested live* have been tried against AltAmino; the rest say why not.\n"
			"    The synchronous version (`Client`, `SubClient`) has the same functions, without `await`.\n\n"
		),
		"referencia": ("Reference", "Every function, object and error in zarpa, generated from the code.",
		               "Page", "What's in it"),
		"paginas": {
			"cuenta": ("Account client",
			           "What `AsyncClient` does with the account: logging in, your global profile, your "
			           "communities and your global chats."),
			"comunidad": ("Community client",
			              "What a community client (`client.get_community_client(com_id)`) does: chats, blogs, "
			              "members, moderation and the new features of the AltAmino app."),
			"tiempo-real": ("Real time",
			                "The websocket actions (typing, online, live rooms) and the names of the events you "
			                "listen to with `@client.event(...)`."),
			"objetos": ("Objects",
			            "What the functions return. Every object can also be read as the dictionary it comes "
			            "from (`blog[\"title\"]`), and the whole response is in `.data`."),
			"argumentos": ("Arguments",
			               "The constants in `zarpa.objects.args` (also `from zarpa import args`): message, chat "
			               "and ranking types, feature days..."),
			"excepciones": ("Exceptions",
			                "The errors zarpa raises, each one with the AltAmino code behind it. The "
			                "[Errors](../errores.md) guide explains how to catch them."),
		},
		"portada": {
			"titulo": "AltAmino bots in Python",
			"etiqueta": "A Python library for AltAmino",
			"h1": "AltAmino bots that <span>talk, listen and moderate</span>",
			"entrada": ("zarpa logs in, signs the requests and keeps the websocket open. "
			            "Your bot only has to say what to do."),
			"empezar": "Your first bot in 5 minutes",
			"referencia": "Browse every function",
			"vistazo": "A bot that answers, in 15 lines",
			"saludo": "Hi, {nick}!",
			"comando": "!hello",
			"funcion": "hello",
			"secciones": ("Where to start", "Examples"),
		},
	},
}


def idioma(config) -> str:
	return "en" if config.theme["language"] == "en" else "es"


def pagina_referencia(textos: dict, archivo: str) -> str:
	titulo, intro = textos["paginas"][archivo]
	partes = [f"# {titulo}\n\n{intro}\n\n{textos['aviso_referencia']}"]
	for objeto in OBJETOS[archivo]:
		partes.append(f"::: {objeto}\n")
	return "\n".join(partes)


def indice_referencia(textos: dict) -> str:
	titulo, intro, pagina, que = textos["referencia"]
	filas = "\n".join(f"| [{t}]({archivo}.md) | {i} |" for archivo, (t, i) in textos["paginas"].items())
	return f"# {titulo}\n\n{intro}\n\n{textos['aviso_referencia']}| {pagina} | {que} |\n|---|---|\n{filas}\n"


def on_files(files: Files, config) -> Files:
	textos = TEXTOS[idioma(config)]
	files.append(File.generated(config, "referencia/index.md", content=indice_referencia(textos)))
	for archivo in OBJETOS:
		files.append(File.generated(config, f"referencia/{archivo}.md", content=pagina_referencia(textos, archivo)))
	if idioma(config) == "en":
		#la web inglesa usa las imágenes y el estilo de docs/
		docs = Path(config["docs_dir"]).parent
		for carpeta in ("imagenes", "estilo"):
			for ruta in sorted((docs / carpeta).iterdir()):
				files.append(File(f"{carpeta}/{ruta.name}", str(docs), config["site_dir"], config["use_directory_urls"]))
	return files


def caja(m: re.Match, textos: dict) -> str:
	tipo = AVISOS[m.group(1)]
	lineas = [re.sub(r"^> ?", "", linea) for linea in m.group(2).rstrip("\n").split("\n")]
	cuerpo = "\n".join(f"    {linea}" if linea else "" for linea in lineas)
	return f'!!! {tipo} "{textos["avisos"][tipo]}"\n{cuerpo}\n'


def en_linea(texto: str) -> str:
	"""El markdown de una celda (código y negrita) en HTML."""
	texto = html.escape(texto.replace("\\|", "|"), quote=False)
	texto = re.sub(r"`([^`]+)`", r"<code>\1</code>", texto)
	return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", texto)


def tabla_de(markdown: str, seccion: str) -> tuple[int, int, list[list[str]]] | None:
	"""La primera tabla de una sección (## ...): dónde empieza, dónde acaba y sus filas."""
	titulo = re.search(rf"^## .*{re.escape(seccion)}.*$", markdown, re.MULTILINE)
	if not titulo:
		return None
	tabla = re.search(r"(?:^\|.*\|[ \t]*\n?)+", markdown[titulo.end():], re.MULTILINE)
	if not tabla:
		return None
	inicio, fin = titulo.end() + tabla.start(), titulo.end() + tabla.end()
	filas = [[c.strip() for c in re.split(r"(?<!\\)\|", linea)[1:-1]] for linea in tabla.group(0).strip().split("\n")[2:]]
	return inicio, fin, filas


ENLACE = re.compile(r"\[(.+?)\]\((.+?)\)")


def tarjetas_guias(filas: list[list[str]]) -> str:
	tarjetas = []
	for i, (icono, enlace, texto) in enumerate(filas):
		m = ENLACE.fullmatch(enlace)
		if not m:
			continue
		clase = "zarpa-tarjeta zarpa-tarjeta--destacada" if i == 0 else "zarpa-tarjeta"
		tarjetas.append(
			f'<a class="{clase}" href="{m.group(2)}"><span class="zarpa-tarjeta__icono">{icono}</span>'
			f'<strong>{en_linea(m.group(1))}</strong><span class="zarpa-tarjeta__texto">{en_linea(texto)}</span></a>')
	return '<div class="zarpa-tarjetas">\n' + "\n".join(tarjetas) + "\n</div>\n"


def tarjetas_ejemplos(filas: list[list[str]], salto: str) -> str:
	tarjetas = []
	for enlace, texto in filas:
		m = ENLACE.fullmatch(enlace)
		if not m:
			continue
		ruta = m.group(2).removeprefix(salto)
		tarjetas.append(
			f'<a class="zarpa-tarjeta zarpa-tarjeta--ejemplo" href="{GITHUB}{ruta}">'
			f'<strong>{en_linea(m.group(1))}</strong><span class="zarpa-tarjeta__texto">{en_linea(texto)}</span></a>')
	return '<div class="zarpa-tarjetas zarpa-tarjetas--ejemplos">\n' + "\n".join(tarjetas) + "\n</div>\n"


def portada(markdown: str, textos: dict, salto: str) -> str:
	"""El README de docs/ como página de inicio."""
	p = textos["portada"]
	#todo lo de antes de la primera sección (logo, título, entrada) pasa a la cabecera grande
	primera = re.search(r"^## ", markdown, re.MULTILINE)
	resto = markdown[primera.start():] if primera else markdown
	for seccion, convertir in ((p["secciones"][0], tarjetas_guias),
	                           (p["secciones"][1], lambda filas: tarjetas_ejemplos(filas, salto))):
		tabla = tabla_de(resto, seccion)
		if tabla:
			inicio, fin, filas = tabla
			resto = resto[:inicio] + convertir(filas) + resto[fin:]
	#sin los emojis de los títulos: la portada ya tiene sus iconos
	resto = re.sub(r"^## [^\w\s`*]+\s*", "## ", resto, flags=re.MULTILINE)
	#el enlace final, como botón
	resto = re.sub(r'<p align="center">\s*<a href="([^"]+)"><b>(.+?)</b></a>\s*</p>',
	               r'<p class="zarpa-final"><a class="md-button md-button--primary" href="\1">\2</a></p>', resto)
	codigo = CODIGO.replace("{saludo}", p["saludo"]).replace("{comando}", p["comando"]).replace("{funcion}", p["funcion"])
	cabecera = (
		'<div class="zarpa-portada">\n'
		'<img class="zarpa-portada__logo" src="imagenes/zarpa.svg" alt="">\n'
		f'<p class="zarpa-portada__etiqueta">{p["etiqueta"]}</p>\n'
		f'<h1 class="zarpa-portada__titulo">{p["h1"]}</h1>\n'
		f'<p class="zarpa-portada__entrada">{p["entrada"]}</p>\n'
		'<p class="zarpa-portada__acciones">'
		f'<a class="md-button md-button--primary" href="primer-bot.md">{p["empezar"]}</a>'
		f'<a class="md-button" href="referencia/index.md">{p["referencia"]}</a></p>\n'
		'<p class="zarpa-portada__instalar"><code>pip install zarpa</code></p>\n'
		'</div>\n\n'
		'<div class="zarpa-ventana" markdown>\n'
		f'<p class="zarpa-ventana__barra"><span></span><span></span><span></span><em>bot.py · {p["vistazo"]}</em></p>\n\n'
		f"{codigo}\n\n"
		"</div>\n\n"
	)
	return cabecera + resto


def adaptar(markdown: str, es_indice: bool, lengua: str = "es") -> str:
	"""Una página de docs/ (pensada para GitHub) lista para la web."""
	textos = TEXTOS[lengua]
	#lo que está fuera de docs/: un nivel más arriba en español, dos en inglés (docs/en/)
	salto = "../" if lengua == "es" else "../../"
	carpeta = "docs/" if lengua == "es" else "docs/en/"
	if es_indice:
		markdown = portada(markdown, textos, salto)
	else:
		#la cabecera: todo lo que hay antes del primer título
		titulo = re.search(r"^# ", markdown, re.MULTILINE)
		if titulo:
			markdown = markdown[titulo.start():]
		markdown = re.sub(r"\n---\s*\n+<div align=\"center\">.*?</div>\s*$", "\n", markdown, flags=re.DOTALL)
	markdown = re.sub(r"^> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\n((?:>.*\n?)*)",
	                  lambda m: caja(m, textos), markdown, flags=re.MULTILINE)
	markdown = re.sub(rf"\(https://github\.com/mihzuk/zarpa/blob/main/{carpeta}([a-z-]+\.md)(#[^)]*)?\)",
	                  lambda m: f"({m.group(1)}{m.group(2) or ''})", markdown)

	def fuera(m: re.Match) -> str:
		ruta, ancla = m.group(1), m.group(2) or ""
		base = GITHUB if "." in ruta.rsplit("/", 1)[-1] else CARPETA_GITHUB
		return f"]({base}{ruta}{ancla})"
	markdown = re.sub(rf"\]\({re.escape(salto)}([^)#\s]*)(#[^)]*)?\)", fuera, markdown)
	if es_indice:
		#el HTML de la portada no pasa por MkDocs: sus enlaces se escriben ya como en la web
		markdown = re.sub(r'href="([a-z-]+(?:/[a-z-]+)?)\.md(#[^"]*)?"',
		                  lambda m: f'href="{m.group(1).removesuffix("index")}{"/" if not m.group(1).endswith("index") else ""}{m.group(2) or ""}"',
		                  markdown)
	return markdown


def on_page_markdown(markdown: str, page, config, files) -> str:
	if page.file.generated_by:
		return markdown
	es_indice = page.file.src_uri == "README.md"
	if es_indice:
		page.meta["hide"] = ["navigation", "toc"]
		page.meta["title"] = TEXTOS[idioma(config)]["portada"]["titulo"]
	return adaptar(markdown, es_indice, idioma(config))
