from __future__ import annotations
from zarpa.objects.args import wsEvent
from zarpa.objects.resp import Event
from typing import Any, Callable, TypeVar

#el tipo de la función que se registra, para que el decorador la devuelva igual
F = TypeVar("F", bound=Callable[..., Any])


class Router:
    def __init__(self) -> None:
        self.handlers: dict[str | int, list[Callable[..., Any]]] = {}
        self.middlewares: dict[str | int, list[Callable[..., Any]]] = {}
        self.error_handlers: set[Callable[..., Any]] = set()

    def add_error_handler(self, handler: F) -> F:
        """Registers an error handler"""
        self.error_handlers.add(handler)
        return handler

    def error_handler(self) -> Callable[[F], F]:
        """Decorator to register an error handler"""
        def registerHandler(handler: F) -> F:
            self.add_error_handler(handler)
            return handler
        return registerHandler
    
    def add_router(self, router: "Router") -> None:
        """Merge a router's handlers and middlewares into this one"""
        for type_, funcs in router.handlers.items():
            if type_ in self.handlers:
                self.handlers[type_].extend(funcs)
            else:
                self.handlers[type_] = list(funcs)

        for type_, funcs in router.middlewares.items():
            if type_ in self.middlewares:
                self.middlewares[type_].extend(funcs)
            else:
                self.middlewares[type_] = list(funcs)

    def add_routers(self, *routers: "Router") -> None:
        for router in routers:
            self.add_router(router)

    def event(self, type: str | int = wsEvent.on_text_message) -> Callable[[F], F]:
        """Decorator to register an event handler"""
        def registerHandler(handler: F) -> F:
            self.add_handler(type, handler)
            return handler
        return registerHandler

    def add_handler(self, type: str | int, handler: F) -> F:
        """Registers an event handler for a specific event type"""
        if type in self.handlers:
            self.handlers[type].append(handler)
        else:
            self.handlers[type] = [handler]
        return handler

    def middleware(self, type: str | int = wsEvent.ANY) -> Callable[[F], F]:
        """Decorator to register a middleware"""
        def registerMiddleware(func: F) -> F:
            self.add_middleware(type, func)
            return func
        return registerMiddleware

    def add_middleware(self, type: str | int, middleware: F) -> F:
        """Registers a middleware for a specific event type"""
        if type not in self.middlewares:
            self.middlewares[type] = []
        self.middlewares[type].append(middleware)
        return middleware

    def command(self, commands: list[str]) -> Callable[[F], F]:
        """Decorator to register a command handler"""
        def registerCommands(handler: F) -> F:
            self.add_command(commands, handler)
            return handler
        return registerCommands

    def add_command(self, commands: list[str], handler: Callable[..., Any]) -> Callable[..., Any]:
        """Registers a command handler for messages"""
        wrapped = self.command_validator(commands, handler)
        setattr(wrapped, "commands", list(commands))  #para is_command
        if wsEvent.on_text_message in self.handlers:
            self.handlers[wsEvent.on_text_message].append(wrapped)
        else:
            self.handlers[wsEvent.on_text_message] = [wrapped]
        return wrapped

    @staticmethod
    def command_validator(commands: list[str], handler: Callable[..., Any]) -> Callable[..., Any]:
        def wrapped_handler(data: Event) -> None:
            if not isinstance(data.message.content, str):
                return
            message_content = data.message.content.lower()
            for command in commands:
                if message_content.startswith(command.lower()):
                    data.message.content = data.message.content[len(command):].strip()
                    handler(data)
                    break
        return wrapped_handler

    def is_command(self, message: str) -> bool:
        """If a message starts with one of the registered commands."""
        if not message or not isinstance(message, str):
            return False
        message = message.lower().strip()
        for handler in self.handlers.get(wsEvent.on_text_message, []):
            for command in getattr(handler, "commands", ()):
                if message.startswith(command.lower()):
                    return True
        return False
