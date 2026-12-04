from typing import Any
from zarpa.utils import log
from zarpa.objects.args import wsEvent, ws_message_methods, ws_chat_action_end, ws_chat_action_start, ws_message_types, notification_types
from zarpa.objects.resp import Event

from zarpa.ws import MiddlewareStopException
from zarpa.ws.router import Router


class MessageHandler(Router):
	"""Dispatches incoming socket events to registered handlers"""

	def __init__(self) -> None:
		super().__init__()


	def call(self, data: dict[str, Any]) -> None:
		"""
		call the event handler

		**parameters**
		- data : data from web socket
		"""
		log.debug(f"[WS][receive]: {data}")
		if data.get("o") is None:return  #como el asíncrono: sin «o» no hay evento
		data_object = Event(data["o"], self)
		method = ws_message_methods.get(data["t"])
		if method in ("chat_action_start", "chat_action_end") :
			#AltAmino manda la acción en una lista: ["Typing"]
			actions = data['o'].get('actions')
			key = actions[0] if isinstance(actions, list) and actions else actions
			ws_event = ws_chat_action_start.get(key) if method == "chat_action_start" else ws_chat_action_end.get(key)
		elif method == "chat_message":
			key = f"{data['o']['chatMessage']['type']}:{data['o']['chatMessage'].get('mediaType', 0)}"
			ws_event = ws_message_types.get(key)
		elif method == "notification":
			payload = data["o"].get("payload") or {}
			key = payload.get("notifType")
			ws_event = notification_types.get(key) if isinstance(key, int) else None
		else:
			key = "unknown"
			ws_event="unknown"
		

		try:
			self._run_middlewares(data_object, ws_event, key, method)
		except MiddlewareStopException:
			log.debug(f"[ws][middleware] Event {ws_event} stopped by middleware")
			return
		for key in dict.fromkeys((wsEvent.ANY, ws_event, key, method)):  #sin repetir: «unknown» puede venir dos veces
			if key not in self.handlers:
				continue
			for func in self.handlers[key]:
				try:
					func(data_object)
				except Exception as e:
					#como el asíncrono: a los manejadores de errores, o al registro si no hay
					if self.error_handlers:
						for x in self.error_handlers:
							x(e, data_object)
					else:
						log.error(f"[ws][event][{func}] Error: {e}")



	def _run_middlewares(self, data: Event, ws_event: Any, key: Any, method: Any) -> None:
		middlewares_to_run = []

		for key in dict.fromkeys((wsEvent.ANY, ws_event, key, method)):  #sin repetir: «unknown» puede venir dos veces
			if key and key in self.middlewares:
				middlewares_to_run.extend(self.middlewares[key])

		for middleware in middlewares_to_run:
			try:
				result = middleware(data)
				if result is False:
					raise MiddlewareStopException()
			except MiddlewareStopException:
				raise
			except Exception as e:
				if self.error_handlers:
					for x in self.error_handlers:
						x(e, data)
				else:
					log.error(f"[WS][middleware][{middleware}] Error: {e}")