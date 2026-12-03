from __future__ import annotations

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _version

from zarpabot.utils import log, loglevel

from zarpabot.utils.generators import Generator
import zarpabot.utils.exceptions as exceptions
import zarpabot.objects.resp as respObject
import zarpabot.objects.args as args


from zarpabot.clients.client import Client
from zarpabot.clients.sub_client import SubClient

from zarpabot.clients._async.client import Client as AsyncClient
from zarpabot.clients._async.sub_client import SubClient as AsyncSubClient




def set_log_level(level: int | str = loglevel.INFO):
	"""
	Sets the logging level.

	:param level: The new logging level (loglevel.DISABLE, loglevel.INFO ...).
	"""
	log.set_level(level)


def enable_file_logging(log_file: str = 'zarpabot.log'):
	"""
	Enables logging to a file.

	:param log_file: The file where logs will be written.
	"""
	log.enable_file_logging(log_file)


def disable_file_logging():
	"""
	Disables logging to a file.
	"""
	if log.log_to_file:
		log.log_to_file = False
		log.logger.removeHandler(log.logger.handlers[-1])


try:
	__version__ = _version("zarpabot")
except PackageNotFoundError:
	#sin instalar (por ejemplo, ejecutando desde el código fuente)
	__version__ = "0.1.0"
__title__ = "zarpabot"
__license__ = "MIT"
__copyright__ = "Copyright 2025 alx0rr; Copyright 2026 mihzuk"
__project_link__ = "https://github.com/mihzuk/zarpabot"
