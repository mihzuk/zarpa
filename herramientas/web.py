"""El hook de MkDocs que convierte docs/ en la web (https://mihzuk.github.io/zarpa/).

Las páginas de docs/ están escritas para leerse en GitHub. Para la web:
- se quita la cabecera (logo y ruta) y el pie (anterior · índice · siguiente) de cada página: la
  web ya tiene su menú;
- los avisos de GitHub (> [!NOTE], > [!WARNING]...) pasan a cajas de Material;
- los enlaces a lo que no está en docs/ (ejemplos, README, CHANGELOG...) van a GitHub;
- la referencia de funciones se genera desde el código, con mkdocstrings.
"""
from __future__ import annotations

import re

from mkdocs.structure.files import File, Files

GITHUB = "https://github.com/mihzuk/zarpa/blob/main/"
CARPETA_GITHUB = "https://github.com/mihzuk/zarpa/tree/main/"

#aviso de GitHub -> (tipo de caja de Material, título)
AVISOS = {
	"NOTE": ("note", "Nota"),
	"TIP": ("tip", "Consejo"),
	"IMPORTANT": ("info", "Importante"),
	"WARNING": ("warning", "Atención"),
	"CAUTION": ("danger", "Cuidado"),
}

AVISO = re.compile(r"^> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\n((?:>.*\n?)*)", re.MULTILINE)
PIE = re.compile(r"\n---\s*\n+<div align=\"center\">.*?</div>\s*$", re.DOTALL)
FUERA = re.compile(r"\]\(\.\./([^)#\s]*)(#[^)]*)?\)")
DOCS_GITHUB = re.compile(r"\(https://github\.com/mihzuk/zarpa/blob/main/docs/([a-z-]+\.md)(#[^)]*)?\)")
HTML_MD = re.compile(r'href="([a-z-]+)\.md(#[^"]*)?"')

AVISO_REFERENCIA = (
	"!!! info \"Generada desde el código\"\n"
	"    Esta página sale de las explicaciones que lleva cada función en el código (en inglés).\n"
	"    Las que dicen *tested live* se han probado contra AltAmino; las demás dicen por qué no.\n"
	"    La versión síncrona (`Client`, `SubClient`) tiene las mismas funciones, sin `await`.\n\n"
)

#las páginas de la referencia: (archivo, título, introducción, módulos o clases)
REFERENCIA = [
	("cuenta", "Cliente de la cuenta",
	 "Lo que hace `AsyncClient` con la cuenta: iniciar sesión, tu perfil global, tus comunidades y "
	 "tus chats globales.",
	 ["zarpa.api._async.auth", "zarpa.api._async.users", "zarpa.api._async.communities",
	  "zarpa.api._async.chats", "zarpa.api._async.altteam"]),
	("comunidad", "Cliente de una comunidad",
	 "Lo que hace el cliente de una comunidad (`client.get_community_client(com_id)`): chats, "
	 "blogs, miembros, moderación y lo nuevo de la app de AltAmino.",
	 ["zarpa.api._async.sub.chats", "zarpa.api._async.sub.blogs", "zarpa.api._async.sub.users",
	  "zarpa.api._async.sub.community", "zarpa.api._async.sub.extras", "zarpa.api._async.sub.adm",
	  "zarpa.api._async.sub.altacm"]),
	("tiempo-real", "Tiempo real",
	 "Las acciones del websocket (escribiendo, en línea, salas en directo) y los nombres de los "
	 "eventos que se escuchan con `@client.event(...)`.",
	 ["zarpa.ws._async.actions.SocketActions", "zarpa.objects.args.ws_event_types"]),
	("objetos", "Objetos",
	 "Lo que devuelven las funciones. Cada objeto se lee también como el diccionario del que sale "
	 "(`blog[\"title\"]`), y la respuesta entera está en `.data`.",
	 ["zarpa.objects.resp.base_object", "zarpa.objects.resp.user", "zarpa.objects.resp.chat",
	  "zarpa.objects.resp.blogs", "zarpa.objects.resp.comments", "zarpa.objects.resp.communities",
	  "zarpa.objects.resp.account", "zarpa.objects.resp.auth", "zarpa.objects.resp.event",
	  "zarpa.objects.resp.extras", "zarpa.objects.resp.from_code", "zarpa.objects.resp.media",
	  "zarpa.objects.resp.store"]),
	("argumentos", "Argumentos",
	 "Las constantes de `zarpa.objects.args` (también `from zarpa import args`): tipos de mensaje, "
	 "de chat, de ranking, días para destacar...",
	 ["zarpa.objects.args"]),
	("excepciones", "Excepciones",
	 "Los errores que lanza zarpa, cada uno con el código de AltAmino que lo provoca. La guía de "
	 "[Errores](../errores.md) explica cómo capturarlos.",
	 ["zarpa.utils.exceptions"]),
]


def pagina_referencia(titulo: str, intro: str, objetos: list[str]) -> str:
	partes = [f"# {titulo}\n\n{intro}\n\n{AVISO_REFERENCIA}"]
	for objeto in objetos:
		partes.append(f"::: {objeto}\n")
	return "\n".join(partes)


def indice_referencia() -> str:
	filas = "\n".join(f"| [{titulo}]({archivo}.md) | {intro} |" for archivo, titulo, intro, _ in REFERENCIA)
	return ("# Referencia\n\nTodas las funciones, objetos y errores de zarpa, generados desde el código.\n\n"
	        f"{AVISO_REFERENCIA}| Página | Qué hay |\n|---|---|\n{filas}\n")


def on_files(files: Files, config) -> Files:
	files.append(File.generated(config, "referencia/index.md", content=indice_referencia()))
	for archivo, titulo, intro, objetos in REFERENCIA:
		files.append(File.generated(config, f"referencia/{archivo}.md", content=pagina_referencia(titulo, intro, objetos)))
	return files


def caja(m: re.Match) -> str:
	tipo, titulo = AVISOS[m.group(1)]
	lineas = [re.sub(r"^> ?", "", linea) for linea in m.group(2).rstrip("\n").split("\n")]
	return f'!!! {tipo} "{titulo}"\n' + "\n".join(f"    {linea}" if linea else "" for linea in lineas) + "\n"


def adaptar(markdown: str, es_indice: bool) -> str:
	"""Una página de docs/ (pensada para GitHub) lista para la web."""
	if not es_indice:
		#la cabecera: todo lo que hay antes del primer título
		titulo = re.search(r"^# ", markdown, re.MULTILINE)
		if titulo:
			markdown = markdown[titulo.start():]
		markdown = PIE.sub("\n", markdown)
	markdown = AVISO.sub(caja, markdown)
	markdown = DOCS_GITHUB.sub(lambda m: f"({m.group(1)}{m.group(2) or ''})", markdown)

	def fuera(m: re.Match) -> str:
		ruta, ancla = m.group(1), m.group(2) or ""
		base = GITHUB if "." in ruta.rsplit("/", 1)[-1] else CARPETA_GITHUB
		return f"]({base}{ruta}{ancla})"
	markdown = FUERA.sub(fuera, markdown)
	if es_indice:
		#el HTML del índice no pasa por MkDocs: sus enlaces se escriben ya como en la web
		markdown = markdown.replace('href="../README.md"', f'href="{GITHUB}README.md"')
		markdown = HTML_MD.sub(lambda m: f'href="{m.group(1)}/{m.group(2) or ""}"', markdown)
	return markdown


def on_page_markdown(markdown: str, page, config, files) -> str:
	if page.file.generated_by:
		return markdown
	return adaptar(markdown, page.file.src_uri == "README.md")
