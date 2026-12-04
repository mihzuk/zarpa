from __future__ import annotations

from collections.abc import ItemsView, Iterator, KeysView, Mapping, ValuesView
import warnings
from typing import TYPE_CHECKING, Any, ClassVar


class BaseObject:
    """
    A reply of AltAmino with its fields as attributes (``blog.title``). It is also read like the
    dict it comes from (``blog["title"]``, ``blog.get("title")``, ``"title" in blog``,
    ``blog.keys()``...), so the code that used the dict keeps working. The whole reply is in
    ``data``.
    """
    api_message: str | None
    api_statuscode: str | None
    api_duration: str | None
    api_timestamp: str | None
    data: dict[str, Any]

    def __init__(self, data: dict[str, Any]):
        self.data = data or {}
        self.api_message = self.data.get("api:message")
        self.api_statuscode = self.data.get("api:statuscode")
        self.api_duration = self.data.get("api:duration")
        self.api_timestamp = self.data.get("api:timestamp")

    #los nombres de antes de cada atributo (viejo -> nuevo): aún valen, con un aviso
    _ALIAS: ClassVar[dict[str, str]] = {}

    #fuera de mypy: así un nombre mal escrito sigue siendo un error de tipos
    if not TYPE_CHECKING:
        def __getattr__(self, name: str) -> Any:
            #solo llega aquí lo que no es un atributo del objeto
            nuevo = type(self)._ALIAS.get(name)
            if nuevo is None:
                raise AttributeError(f"{type(self).__name__!r} object has no attribute {name!r}")
            warnings.warn(f"{type(self).__name__}.{name} is deprecated and will be removed in zarpa 2.0; use .{nuevo}",
                          DeprecationWarning, stacklevel=2)
            return getattr(self, nuevo)

    #leerlo como el diccionario de la respuesta
    def __getitem__(self, key: str) -> Any:
        return self.data[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def __contains__(self, key: object) -> bool:
        return key in self.data

    def __iter__(self) -> Iterator[str]:
        return iter(self.data)

    def __len__(self) -> int:
        return len(self.data)

    def keys(self) -> KeysView[str]:
        return self.data.keys()

    def values(self) -> ValuesView[Any]:
        return self.data.values()

    def items(self) -> ItemsView[str, Any]:
        return self.data.items()

    def __eq__(self, other: object) -> bool:
        #igual a un diccionario con los mismos datos; entre objetos, solo si es el mismo
        if isinstance(other, dict):
            return self.data == other
        return NotImplemented

    __hash__ = object.__hash__

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.data!r})"


Mapping.register(BaseObject)
