from __future__ import annotations

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _version

from zarpa.utils import log, loglevel

from zarpa.utils.generators import Generator
from zarpa.utils.pagination import Page, paginate, paginate_sync
import zarpa.utils.exceptions as exceptions
import zarpa.objects.resp as respObject
import zarpa.objects.args as args


from zarpa.clients.client import Client
from zarpa.clients.sub_client import SubClient

from zarpa.clients._async.client import Client as AsyncClient
from zarpa.clients._async.sub_client import SubClient as AsyncSubClient




def set_log_level(level: int | str = loglevel.INFO) -> None:
	"""
	Sets the logging level.

	:param level: The new logging level (loglevel.DISABLE, loglevel.INFO ...).
	"""
	log.set_level(level)


def enable_file_logging(log_file: str = 'zarpa.log') -> None:
	"""
	Enables logging to a file.

	:param log_file: The file where logs will be written.
	"""
	log.enable_file_logging(log_file)


def disable_file_logging() -> None:
	"""
	Disables logging to a file.
	"""
	if log.log_to_file:
		log.log_to_file = False
		log.logger.removeHandler(log.logger.handlers[-1])


try:
	__version__ = _version("zarpa")
except PackageNotFoundError:
	#sin instalar (por ejemplo, ejecutando desde el código fuente)
	__version__ = "0.12.0"
__title__ = "zarpa"
__license__ = "MIT"
__copyright__ = "Copyright 2025 alx0rr; Copyright 2026 mihzuk"
__project_link__ = "https://github.com/mihzuk/zarpa"

__all__ = [
	"AsyncClient", "AsyncSubClient", "Client", "Generator", "Page", "SubClient", "args", "disable_file_logging",
	"enable_file_logging", "exceptions", "log", "loglevel", "paginate", "paginate_sync", "respObject", "set_log_level",
]
