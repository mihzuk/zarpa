"""Objetos de respuesta de la tienda, stickers, burbujas, marcos, propinas, visitas, categorías,
reacciones, marcadores, la carpeta compartida, clubs de fans, reportes y avisos.

Todos se leen también como el diccionario de AltAmino del que salen (ver BaseObject)."""
from __future__ import annotations
from typing import Any

from .base_object import BaseObject
from .blogs import Wiki
from .user import UserProfile


class StoreItem(BaseObject):
    """Un artículo de la tienda (un marco, una burbuja o una colección de stickers)."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        basic = self.data.get("itemBasicInfo") or {}
        restriction = self.data.get("itemRestrictionInfo") or {}
        self.objectId: str | None = self.data.get("refObjectId")
        self.objectType: int | None = self.data.get("refObjectType")
        self.object: dict[str, Any] = self.data.get("refObject") or {}
        self.name: str | None = basic.get("name")
        self.icon: str | None = basic.get("icon")
        self.restrictType: int | None = restriction.get("restrictType")
        self.price: int | None = restriction.get("restrictValue")
        self.discountStatus: int | None = restriction.get("discountStatus")
        self.discountValue: int | None = restriction.get("discountValue")
        self.availableDuration: int | None = restriction.get("availableDuration")
        self.createdTime: str | None = self.data.get("createdTime")


class StoreSection(BaseObject):
    """Una sección de la tienda, con una vista previa de sus artículos."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.sectionId: str | None = self.data.get("storeSectionId")
        self.groupId: str | None = self.data.get("sectionGroupId")
        self.name: str | None = self.data.get("name")
        self.itemsCount: int | None = self.data.get("allItemsCount")
        self.previewItems: list[StoreItem] = [StoreItem(x) for x in self.data.get("previewStoreItemList") or []]


class ChatBubble(BaseObject):
    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.bubbleId: str | None = self.data.get("bubbleId")
        self.name: str | None = self.data.get("name")
        self.templateId: str | None = self.data.get("templateId")
        self.bubbleType: int | None = self.data.get("bubbleType")
        self.resourceUrl: str | None = self.data.get("resourceUrl")
        self.coverImage: str | None = self.data.get("coverImage")
        self.backgroundImage: str | None = self.data.get("backgroundImage")
        self.bannerImage: str | None = self.data.get("bannerImage")
        self.config: dict[str, Any] = self.data.get("config") or {}
        self.isActivated: bool | None = self.data.get("isActivated")
        self.isNew: bool | None = self.data.get("isNew")
        self.deletable: bool | None = self.data.get("deletable")
        self.version: int | None = self.data.get("version")
        self.status: int | None = self.data.get("status")


class ChatBubbleTemplate(BaseObject):
    """Una plantilla para crear burbujas de chat propias."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.templateId: str | None = self.data.get("templateId")
        self.name: str | None = self.data.get("name")
        self.description: str | None = self.data.get("description")
        self.materialUrl: str | None = self.data.get("materialUrl")
        self.color: str | None = self.data.get("color")
        self.backgroundMedia = self.data.get("backgroundMedia")
        self.config: dict[str, Any] = self.data.get("config") or {}
        self.comId: int | None = self.data.get("ndcId")


class AvatarFrame(BaseObject):
    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.frameId: str | None = self.data.get("frameId")
        self.name: str | None = self.data.get("name")
        self.description: str | None = self.data.get("description")
        self.icon: str | None = self.data.get("icon")
        self.resourceUrl: str | None = self.data.get("resourceUrl")
        self.frameType: int | None = self.data.get("frameType")
        self.isActivated: bool | None = self.data.get("isActivated")
        self.isNew: bool | None = self.data.get("isNew")
        self.version: int | None = self.data.get("version")
        self.status: int | None = self.data.get("status")


class Tipper(BaseObject):
    """Quien dio monedas a un blog, una wiki o un chat."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.user = UserProfile(self.data.get("tipper") or {})
        self.userId: str | None = self.user.userId
        self.totalCoins: float | None = self.data.get("totalTippedCoins")
        self.lastTippedTime: str | None = self.data.get("lastTippedTime")
        self.lastThankedTime: str | None = self.data.get("lastThankedTime")


class Visitor(BaseObject):
    """Una visita al perfil."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.user = UserProfile(self.data.get("profile") or {})
        self.userId: str | None = self.user.userId
        self.visitTime: str | None = self.data.get("visitTime")


class LiveLayer(BaseObject):
    """Cuánta gente está haciendo algo ahora (chateando, viendo blogs...)."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.topic: str | None = self.data.get("topic")
        self.usersCount: int | None = self.data.get("userProfileCount")
        self.users: list[UserProfile] = [UserProfile(x) for x in self.data.get("userProfileList") or []]


class BlogCategory(BaseObject):
    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.categoryId: str | None = self.data.get("categoryId")
        self.title: str | None = self.data.get("label")
        self.content: str | None = self.data.get("content")
        self.icon: str | None = self.data.get("icon")
        self.blogsCount: int | None = self.data.get("blogsCount")
        self.position: int | None = self.data.get("position")
        self.comId: int | None = self.data.get("ndcId")
        self.status: int | None = self.data.get("status")


class WikiCategory(BaseObject):
    """Una categoría del catálogo."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.categoryId: str | None = self.data.get("categoryId")
        self.title: str | None = self.data.get("label")
        self.content: str | None = self.data.get("content")
        self.icon: str | None = self.data.get("icon")
        self.mediaList = self.data.get("mediaList")
        self.parentCategoryId: str | None = self.data.get("parentCategoryId")
        self.wikisCount: int | None = self.data.get("itemsCount")
        self.subcategoriesCount: int | None = self.data.get("subcategoriesCount")
        self.position: int | None = self.data.get("position")
        self.comId: int | None = self.data.get("ndcId")


class CatalogCategory(BaseObject):
    """Una categoría del catálogo con sus subcategorías y sus wikis."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.category = WikiCategory(self.data.get("itemCategory") or {})
        self.subcategories: list[WikiCategory] = [WikiCategory(x) for x in self.data.get("itemCategoryList") or []]
        self.wikis: list[Wiki] = [Wiki(x) for x in self.data.get("itemList") or []]


class Reaction(BaseObject):
    """Una reacción de un mensaje o un blog, con cuántos la pusieron."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.key: str | None = self.data.get("key")
        self.kind: int | str | None = self.data.get("kind")
        self.value: str | None = self.data.get("value")
        self.icon: str | None = self.data.get("icon")
        self.count: int | None = self.data.get("count")
        self.selected: bool | None = self.data.get("selected")


class Bookmark(BaseObject):
    """Algo guardado en marcadores."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.objectId: str | None = self.data.get("refObjectId")
        self.objectType: int | None = self.data.get("refObjectType")
        self.object: dict[str, Any] = self.data.get("refObject") or {}
        self.bookmarkedTime: str | None = self.data.get("bookmarkedTime")


class SharedFile(BaseObject):
    """Un archivo de la carpeta compartida."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.fileId: str | None = self.data.get("fileId")
        self.title: str | None = self.data.get("title")
        self.description: str | None = self.data.get("description")
        self.fileType: int | None = self.data.get("fileType")
        self.media = self.data.get("media")
        self.author = UserProfile(self.data.get("author") or {})
        self.votesCount: int | None = self.data.get("votesCount")
        self.votedValue: int | None = self.data.get("votedValue")
        self.commentsCount: int | None = self.data.get("commentsCount")
        self.status: int | None = self.data.get("status")
        self.createdTime: str | None = self.data.get("createdTime")
        self.modifiedTime: str | None = self.data.get("modifiedTime")


class SharedFolder(BaseObject):
    """Una carpeta de la carpeta compartida."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.folderId: str | None = self.data.get("folderId")
        self.title: str | None = self.data.get("title")
        self.description: str | None = self.data.get("description")
        self.folderType: int | None = self.data.get("folderType")
        self.filesCount: int | None = self.data.get("filesCount")
        self.coverMediaList = self.data.get("coverMediaList")
        self.author = UserProfile(self.data.get("author") or {})
        self.status: int | None = self.data.get("status")
        self.createdTime: str | None = self.data.get("createdTime")
        self.modifiedTime: str | None = self.data.get("modifiedTime")


class FanClub(BaseObject):
    """El club de fans de alguien, visto por la cuenta (si es fan, cuándo caduca...)."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.userId: str | None = self.data.get("targetUid")
        self.user = UserProfile(self.data.get("targetUserProfile") or {})
        self.comId: int | None = self.data.get("ndcId")
        self.community: dict[str, Any] = self.data.get("community") or {}
        self.isFan: bool = self.data.get("fansStatus") == 1
        self.isAutoRenew: bool | None = self.data.get("isAutoRenew")
        self.createdTime: str | None = self.data.get("createdTime")
        self.renewedTime: str | None = self.data.get("renewedTime")
        self.expiredTime: str | None = self.data.get("expiredTime")


class Fan(BaseObject):
    """Un fan de un club."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.userId: str | None = self.data.get("uid")
        self.user = UserProfile(self.data.get("fansUserProfile") or {})
        self.expiredTime: str | None = self.data.get("expiredTime")


class ReportLog(BaseObject):
    """Un reporte de algo (para el staff)."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.objectId: str | None = self.data.get("objectId")
        self.flagType: int | None = self.data.get("flagType")
        self.message: str | None = self.data.get("message")
        self.reporterId: str | None = self.data.get("reporterUid")
        self.reporter = UserProfile(self.data.get("reporter") or {})
        self.mediaList = self.data.get("mediaList")
        self.createdTime: str | None = self.data.get("createdTime")


class Notice(BaseObject):
    """Un aviso de la comunidad (advertencias, sanciones...)."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.noticeId: str | None = self.data.get("noticeId")
        self.notificationId: str | None = self.data.get("notificationId")
        self.title: str | None = self.data.get("title")
        self.comId: int | None = self.data.get("ndcId")
        self.targetUser: dict[str, Any] = self.data.get("targetUser") or {}
        self.operator: dict[str, Any] = self.data.get("operator") or {}
        self.status: int | None = self.data.get("status")
        self.type: int | None = self.data.get("type")
        self.createdTime: str | None = self.data.get("createdTime")


class PushSetting(BaseObject):
    """Si llegan las notificaciones de una comunidad al móvil."""

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        self.comId: int | None = self.data.get("ndc_id")
        self.name: str | None = self.data.get("name")
        self.icon: str | None = self.data.get("icon")
        self.pushEnabled: bool | None = self.data.get("pushEnabled")
