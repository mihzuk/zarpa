"""El hook de MkDocs que convierte docs/ en la web (https://mihzuk.github.io/zarpa/).

Las páginas de docs/ (en español) y de docs/en/ (en inglés) están escritas para leerse en GitHub.
Para la web:
- se quita la cabecera (logo y ruta) y el pie (anterior · índice · siguiente) de cada página: la
  web ya tiene su menú;
- los avisos de GitHub (> [!NOTE], > [!WARNING]...) pasan a cajas de Material;
- los enlaces a lo que no está en docs/ (ejemplos, README, CHANGELOG...) van a GitHub;
- la portada (README.md) se convierte en una página de inicio: la presentación con un bot de
  ejemplo y las guías como el índice de un libro;
- la referencia de funciones se genera desde el código, con mkdocstrings.

mkdocs.yml construye la web en español y mkdocs.en.yml, la inglesa (en /en/).
"""
from __future__ import annotations

import html
import os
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
	#la otra plataforma
	"anarchy": ["zarpa.anarchy.bot", "zarpa.anarchy.objects", "zarpa.anarchy.webhook", "zarpa.anarchy.errors"],
}

#el bot más corto, para la portada (el mismo de primer-bot.md, recortado)
CODIGO = '''```python
import asyncio, os
from zarpa import AsyncClient

client = AsyncClient(
    deviceId=os.environ["ZARPA_DEVICE_ID"])

@client.command(["{comando}"])
async def {funcion}(event):
    nick = event.message.author.nickname
    await event.sub_client.send_message(
        event.message.chatId, f"{saludo}")

async def main():
    await client.login(os.environ["{correo}"],
                       os.environ["{clave}"])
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
		"aviso_anarchy": (
			"!!! info \"Generada desde el código\"\n"
			"    Esta página sale de las explicaciones que lleva cada función en el código (en inglés).\n"
			"    `zarpa.anarchy` es solo asíncrono y sigue la API oficial de bots de Anarchy (`/bot-api/v1`).\n\n"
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
			"anarchy": ("Referencia de Anarchy",
			            "Lo que hay en `zarpa.anarchy`, para los bots de Anarchy (otra app, otra API): el cliente "
			            "`AnarchyBot`, los eventos y objetos, el webhook y los errores. La guía es "
			            "[Bots de Anarchy](../anarchy.md)."),
		},
		"portada": {
			"titulo": "Bots de AltAmino en Python",
			"etiqueta": "Para AltAmino · Python 3.11+ · MIT",
			"h1": "Bots de AltAmino que hablan, escuchan y <em>moderan</em>.",
			"entrada": ("zarpa inicia sesión, firma las peticiones y mantiene el websocket abierto. "
			            "Tu bot solo tiene que decir qué hacer."),
			"empezar": "Tu primer bot en 5 minutos",
			"referencia": "Ver todas las funciones",
			"vistazo": "un bot que contesta",
			"saludo": "¡Hola, {nick}!",
			"comando": "!hola",
			"funcion": "hola",
			"correo": "ZARPA_CORREO",
			"clave": "ZARPA_CLAVE",
			"chat": ("!hola", "¡Hola, Alex!"),
			"tocar": "Tócale al gato",
			"miau": "¡miau!",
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
		"aviso_anarchy": (
			"!!! info \"Generated from the code\"\n"
			"    This page comes from the docstrings in the code.\n"
			"    `zarpa.anarchy` is async only and follows Anarchy's official bot API (`/bot-api/v1`).\n\n"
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
			"anarchy": ("Anarchy reference",
			            "What is in `zarpa.anarchy`, for Anarchy bots (another app, another API): the "
			            "`AnarchyBot` client, events and objects, the webhook and the errors. The guide is "
			            "[Anarchy bots](../anarchy.md)."),
		},
		"portada": {
			"titulo": "AltAmino bots in Python",
			"etiqueta": "For AltAmino · Python 3.11+ · MIT",
			"h1": "AltAmino bots that talk, listen and <em>moderate</em>.",
			"entrada": ("zarpa logs in, signs the requests and keeps the websocket open. "
			            "Your bot only has to say what to do."),
			"empezar": "Your first bot in 5 minutes",
			"referencia": "Browse every function",
			"vistazo": "a bot that answers",
			"saludo": "Hi, {nick}!",
			"comando": "!hello",
			"funcion": "hello",
			"correo": "ZARPA_EMAIL",
			"clave": "ZARPA_PASSWORD",
			"chat": ("!hello", "Hi, Alex!"),
			"tocar": "Pet the cat",
			"miau": "meow!",
			"secciones": ("Where to start", "Examples"),
		},
	},
}


def idioma(config) -> str:
	return "en" if config.theme["language"] == "en" else "es"


def on_config(config):
	#para herramientas/griffe_es.py: solo la web en español lleva las descripciones en español
	os.environ["ZARPA_WEB_LENGUA"] = idioma(config)
	return config


def pagina_referencia(textos: dict, archivo: str) -> str:
	titulo, intro = textos["paginas"][archivo]
	#Anarchy tiene su propio aviso: ni se prueba contra AltAmino ni tiene versión síncrona
	aviso = textos["aviso_anarchy"] if archivo == "anarchy" else textos["aviso_referencia"]
	partes = [f"# {titulo}\n\n{intro}\n\n{aviso}"]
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


def indice_guias(filas: list[list[str]]) -> str:
	"""Las guías como el índice de un libro: número, título y de qué trata."""
	lineas = []
	for i, (_, enlace, texto) in enumerate(filas):
		m = ENLACE.fullmatch(enlace)
		if not m:
			continue
		lineas.append(
			f'<li><a href="{m.group(2)}"><span class="zarpa-indice__numero">{i + 1:02d}</span>'
			f'<span class="zarpa-indice__titulo">{en_linea(m.group(1))}</span>'
			f'<span class="zarpa-indice__texto">{en_linea(texto)}</span></a></li>')
	return '<ol class="zarpa-indice">\n' + "\n".join(lineas) + "\n</ol>\n"


def lista_ejemplos(filas: list[list[str]], salto: str) -> str:
	lineas = []
	for enlace, texto in filas:
		m = ENLACE.fullmatch(enlace)
		if not m:
			continue
		ruta = m.group(2).removeprefix(salto)
		lineas.append(
			f'<li><a href="{GITHUB}{ruta}">{en_linea(m.group(1))}</a>'
			f'<span>{en_linea(texto)}</span></li>')
	return '<ul class="zarpa-ejemplos">\n' + "\n".join(lineas) + "\n</ul>\n"


#el gato que se asoma por encima del código: la franja de código es su cuerpo. Mira al cursor y,
#si lo tocas, da un zarpazo o se va un rato (estilo/zarpa.js)
DIBUJO_GATO = (
	'<svg class="zarpa-gato__dibujo" viewBox="0 0 120 66" aria-hidden="true">'
	#cada oreja va aparte para que pueda moverse sola
	'<g class="zarpa-gato__oreja zarpa-gato__oreja--izq"><path class="zarpa-gato__punta" d="M23 32 L28 2 L52 22 Z"/>'
	'<path class="zarpa-gato__dentro" d="M31 24 L33 11 L44 21 Z"/></g>'
	'<g class="zarpa-gato__oreja zarpa-gato__oreja--der"><path class="zarpa-gato__punta" d="M97 32 L92 2 L68 22 Z"/>'
	'<path class="zarpa-gato__dentro" d="M89 24 L87 11 L76 21 Z"/></g>'
	'<path class="zarpa-gato__cuerpo" d="M24 30 Q32 19 50 20 Q60 17 70 20 Q88 19 96 30 '
	'Q104 44 104 66 L16 66 Q16 44 24 30 Z"/>'
	'<path class="zarpa-gato__mascara" d="M25 29 Q33 21 46 21 Q53 22 60 31 Q67 22 74 21 Q87 21 95 29 '
	'Q100 36 96 45 Q93 55 82 59 Q72 62 60 55 Q48 62 38 59 Q27 55 24 45 Q20 36 25 29 Z"/>'
	'<g class="zarpa-gato__hocico"><ellipse cx="52" cy="52" rx="8.5" ry="5.5"/>'
	'<ellipse cx="68" cy="52" rx="8.5" ry="5.5"/></g>'
	'<g class="zarpa-gato__ojos"><ellipse cx="46" cy="42" rx="6" ry="7"/><ellipse cx="74" cy="42" rx="6" ry="7"/></g>'
	'<g class="zarpa-gato__pupilas"><ellipse cx="46" cy="42" rx="1.6" ry="5"/><ellipse cx="74" cy="42" rx="1.6" ry="5"/></g>'
	'<path class="zarpa-gato__nariz" d="M56.5 52 L63.5 52 L60 56 Z"/>'
	'<path class="zarpa-gato__bigotes" d="M38 53 L10 49 M38 57 L12 60 M82 53 L110 49 M82 57 L108 60"/>'
	'</svg>'
)

#la pata del zarpazo
PATA = (
	'<svg class="zarpa-pata" viewBox="0 0 40 44" aria-hidden="true">'
	'<path class="zarpa-pata__brazo" d="M8 44 L8 22 Q8 6 20 6 Q32 6 32 22 L32 44 Z"/>'
	'<g class="zarpa-pata__almohadillas"><ellipse cx="20" cy="24" rx="6" ry="5"/>'
	'<circle cx="12" cy="15" r="2.6"/><circle cx="20" cy="12" r="2.6"/><circle cx="28" cy="15" r="2.6"/></g>'
	'<path class="zarpa-pata__unas" d="M11 12 Q9 7 10 2 M20 9 Q19 4 20 -1 M29 12 Q31 7 30 2"/>'
	'</svg>'
)


def gato(p: dict) -> str:
	return (
		f'<span class="zarpa-gato" role="button" tabindex="0" aria-label="{p["tocar"]}" title="{p["tocar"]}">'
		f'{DIBUJO_GATO}</span>{PATA}<span class="zarpa-maullido" aria-hidden="true">{p["miau"]}</span>'
	)

#el icono de la app (el de su APK) delante de su nombre, en el rótulo de la portada
APP = '<span class="zarpa-app"><img src="imagenes/altamino.png" alt="" width="22" height="22">AltAmino</span>'

#la raya a mano bajo la palabra en cursiva del título
SUBRAYADO = ('<svg class="zarpa-subrayado" viewBox="0 0 200 24" preserveAspectRatio="none" aria-hidden="true">'
             '<path pathLength="1" d="M4 15 C 52 6, 128 4, 196 10"/><path pathLength="1" d="M14 21 C 72 13, 134 12, 186 16"/></svg>')

#el zarpazo del logo, para separar
ZARPAZO ='<div class="zarpa-zarpazo" aria-hidden="true"><span></span><span></span><span></span></div>\n\n'


def portada(markdown: str, textos: dict, salto: str) -> str:
	"""El README de docs/ como página de inicio."""
	p = textos["portada"]
	#todo lo de antes de la primera sección (logo, título, entrada) pasa a la cabecera
	primera = re.search(r"^## ", markdown, re.MULTILINE)
	resto = markdown[primera.start():] if primera else markdown
	for seccion, convertir in ((p["secciones"][0], indice_guias),
	                           (p["secciones"][1], lambda filas: lista_ejemplos(filas, salto))):
		tabla = tabla_de(resto, seccion)
		if tabla:
			inicio, fin, filas = tabla
			resto = resto[:inicio] + convertir(filas) + resto[fin:]
	#sin los emojis de los títulos
	resto = re.sub(r"^## [^\w\s`*]+\s*", "## ", resto, flags=re.MULTILINE)
	#el enlace final, grande
	resto = re.sub(r'<p align="center">\s*<a href="([^"]+)"><b>(.+?)</b></a>\s*</p>',
	               r'<p class="zarpa-final"><a href="\1">\2</a></p>', resto)
	codigo = CODIGO.replace("{saludo}", p["saludo"]).replace("{comando}", p["comando"]).replace("{funcion}", p["funcion"])
	codigo = codigo.replace("{correo}", p["correo"]).replace("{clave}", p["clave"])
	titulo = p["h1"].replace("</em>", f"{SUBRAYADO}</em>")
	escribe, contesta = p["chat"]
	chat = (
		'<div class="zarpa-chat" aria-hidden="true">'
		f'<p class="zarpa-chat__alguien"><b>Alex</b>{escribe}</p>'
		f'<p class="zarpa-chat__bot"><b>bot</b>{contesta}</p>'
		'</div>\n'
	)
	cabecera = (
		'<div class="zarpa-portada" markdown>\n'
		'<div class="zarpa-portada__texto">\n'
		f'<p class="zarpa-portada__etiqueta">{p["etiqueta"].replace("AltAmino", APP)}</p>\n'
		f'<h1 class="zarpa-portada__titulo">{titulo}</h1>\n'
		f'<p class="zarpa-portada__entrada">{p["entrada"]}</p>\n'
		'<p class="zarpa-portada__acciones">'
		f'<a class="md-button md-button--primary" href="primer-bot.md">{p["empezar"]}</a>'
		f'<a class="zarpa-portada__otro" href="referencia/index.md">{p["referencia"]} →</a></p>\n'
		'<p class="zarpa-portada__instalar"><code>pip install zarpa</code></p>\n'
		'</div>\n'
		'<div class="zarpa-portada__codigo" markdown>\n'
		f"{gato(p)}\n"
		f'<p class="zarpa-portada__archivo">bot.py <span>— {p["vistazo"]}</span></p>\n\n'
		f"{codigo}\n\n"
		f"{chat}"
		"</div>\n"
		"</div>\n\n"
	)
	return cabecera + ZARPAZO + resto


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
		#la portada presenta la documentación sin navegación lateral
		page.meta["hide"] = ["navigation", "toc"]
		page.meta["title"] = TEXTOS[idioma(config)]["portada"]["titulo"]
	if page.file.src_uri == "preguntas.md":
		#las preguntas, antes que nada en el buscador: es donde se busca «cómo hago...»
		page.meta["search"] = {"boost": 3}
	return adaptar(markdown, es_indice, idioma(config))
