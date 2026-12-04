"""Leer lo que se sube a AltAmino: bytes o un archivo abierto, con su tipo."""

from __future__ import annotations

from mimetypes import guess_type
from typing import Any, IO

from zarpa.objects.args import UploadType
from zarpa.utils import exceptions


def read_media(file: bytes | IO[Any], fileType: str | None = None) -> tuple[bytes, str]:
	"""
	The content and the type of a file to upload.

	**Parameters**
	- file : The bytes, or a file opened in binary mode.
	- fileType : image/jpeg, image/png, audio/aac... With bytes it is required; with a file, it is guessed from its name.
	"""
	if isinstance(file, (bytes, bytearray)):
		content = bytes(file)
		name = None
	elif hasattr(file, "read"):
		content = file.read()
		name = getattr(file, "name", None)
	else:
		raise exceptions.UnsupportedArgumentType(f"file: {type(file)}")
	if fileType is None and isinstance(name, str):
		fileType = guess_type(name)[0]
	if fileType is None or fileType not in UploadType.all:
		raise exceptions.SpecifyType(fileType)
	return content, fileType
