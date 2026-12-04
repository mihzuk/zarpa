"""Recorrer listas largas de AltAmino página a página.

AltAmino pagina de dos formas:

- por posición: ``start`` y ``size`` (miembros, chats, ranking, búsquedas...);
- por token: cada página trae el token de la siguiente (mensajes de un chat, blogs recientes).
  Las funciones ``*_page`` devuelven un ``Page`` con sus elementos y ese token.

``paginate`` sirve para las dos: mira qué parámetros tiene la función y pide páginas hasta que
no haya más o hasta llegar a ``limit``.
"""

from __future__ import annotations

import inspect
from asyncio import sleep
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator
from time import sleep as sleep_sync
from dataclasses import dataclass, field
from typing import Any, Generic, TypeVar

T = TypeVar("T")

#por si el servidor devolviera siempre lo mismo: nunca más de estas páginas en una vuelta
MAX_PAGES = 1000


@dataclass
class Page(Generic[T]):
	"""
	A page of a list: its items and the token to ask for the next one (None if it is the last).
	"""
	items: list[T] = field(default_factory=list)
	next_page_token: str | None = None

	def __iter__(self) -> Iterator[T]:
		return iter(self.items)

	def __len__(self) -> int:
		return len(self.items)


async def paginate(
	func: Callable[..., Awaitable[Any]],
	*args: Any,
	size: int = 25,
	limit: int | None = None,
	delay: float = 0,
	**kwargs: Any,
) -> AsyncIterator[Any]:
	"""
	Go through a whole list, page by page.

	**Parameters**
	- func : The function that gives one page. With ``start`` and ``size`` (like ``get_all_users``)
	  or with ``pageToken`` and returning a ``Page`` (like ``get_chat_messages_page``).
	- args, kwargs : Its other arguments (for example the chatId).
	- size : Items per page.
	- limit : Stop after this many items (None: all of them).
	- delay : Seconds to wait between pages, to be gentle with AltAmino.

	**Example**

	```python
	async for user in paginate(sub.get_all_users, size=100, limit=500):
		print(user.nickname)

	async for message in paginate(sub.get_chat_messages_page, chat_id, size=100, limit=1000):
		print(message.content)
	```
	"""
	by_token = _by_token(func)

	given = 0
	start = 0
	token: str | None = None
	seen_tokens: set[str] = set()
	for number in range(MAX_PAGES):
		if number and delay:
			await sleep(delay)
		if by_token:
			page = await func(*args, size=size, pageToken=token, **kwargs)
			items = list(page.items)
			token = page.next_page_token
		else:
			items = list(await func(*args, start=start, size=size, **kwargs))
			start += len(items)
		for item in items:
			if limit is not None and given >= limit:
				return
			yield item
			given += 1
		if not items or (limit is not None and given >= limit):
			return
		if by_token:
			#sin token, o uno repetido: no hay más
			if not token or token in seen_tokens:
				return
			seen_tokens.add(token)
		elif len(items) < size:
			return


def paginate_sync(
	func: Callable[..., Any],
	*args: Any,
	size: int = 25,
	limit: int | None = None,
	delay: float = 0,
	**kwargs: Any,
) -> Iterator[Any]:
	"""
	The same as ``paginate``, for the synchronous client (``for`` instead of ``async for``).

	```python
	for user in paginate_sync(sub.get_all_users, size=100, limit=500):
		print(user.nickname)
	```
	"""
	by_token = _by_token(func)
	given = 0
	start = 0
	token: str | None = None
	seen_tokens: set[str] = set()
	for number in range(MAX_PAGES):
		if number and delay:
			sleep_sync(delay)
		if by_token:
			page = func(*args, size=size, pageToken=token, **kwargs)
			items = list(page.items)
			token = page.next_page_token
		else:
			items = list(func(*args, start=start, size=size, **kwargs))
			start += len(items)
		for item in items:
			if limit is not None and given >= limit:
				return
			yield item
			given += 1
		if not items or (limit is not None and given >= limit):
			return
		if by_token:
			if not token or token in seen_tokens:
				return
			seen_tokens.add(token)
		elif len(items) < size:
			return


def _by_token(func: Callable[..., Any]) -> bool:
	"""True si la función pagina por token; False si por posición. Si no pagina, TypeError."""
	parameters = inspect.signature(func).parameters
	if "pageToken" in parameters:
		return True
	if "start" in parameters:
		return False
	raise TypeError(f"{getattr(func, '__name__', func)} has neither start nor pageToken: it cannot be paginated")
