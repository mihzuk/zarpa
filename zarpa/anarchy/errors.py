"""Los errores de la API de bots de Anarchy (/bot-api/v1)."""
from __future__ import annotations

from typing import Any


class AnarchyError(Exception):
	"""
	An error returned by the Anarchy bot API.

	Check ``error`` (the stable cause, such as ``not_in_chat`` or ``rate_limited``), not ``code``:
	the same ``anarchy:statuscode`` can have several causes.

	:param status: The HTTP status (0 when the server could not be reached).
	:param error: The stable cause (``anarchy:error``).
	:param message: The human readable message (``anarchy:message``).
	:param code: The ``anarchy:statuscode``.
	:param field: Where a malformed request failed (``anarchy:field``), never the value.
	:param retry_after: Seconds to wait before retrying (``Retry-After``).
	:param rule: The rate limit rule that was exceeded (``X-RateLimit-Rule``).
	:param data: The whole JSON body of the response.
	"""

	def __init__(
		self,
		status: int,
		error: str,
		message: str,
		*,
		code: int | None = None,
		field: str | None = None,
		retry_after: float | None = None,
		rule: str | None = None,
		data: dict[str, Any] | None = None,
	) -> None:
		self.status = status
		self.error = error
		self.message = message
		self.code = code
		self.field = field
		self.retry_after = retry_after
		self.rule = rule
		self.data: dict[str, Any] = data or {}
		super().__init__(f"{status} {error}: {message}")


__all__ = ["AnarchyError"]
