from typing import Any
from .base_object import BaseObject

class MediaObject(BaseObject):
	"""
	media object returned by the upload_media function

	"""
	
	def __init__(self, data: dict[str, Any]):
		super().__init__(data)
		self.mediaValue: str | None = data.get("mediaValue")  #el enlace de lo subido