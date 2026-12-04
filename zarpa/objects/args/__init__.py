"""
objects that are used for conveniently passing magic arguments to functions, etc.
"""
from .promotion_types import PromotionTypes
from .gender import Gender
from .sorting import Sorting
from .upload_type import UploadType
from .repair_method import RepairMethod
from .community_modules import CommunityModules
from .administrators_rank import AdministratorsRank
from .vc_join_permissions import VoiceChatJoinPermissions
from .users_types import UsersTypes
from .leaderboard_types import LeaderboardTypes
from .message_type import MessageTypes
from .purchase_types import PurchaseTypes
from .client_types import ClientTypes
from .embed_types import EmbedTypes, AttachedObjectTypes
from .qmode import QuizMode
from .community_join_types import CommunityJoinTypes
from .sorting2 import Sorting2
from .feature_days import FeatureDays
from .strike_time import StrikeTime
from .ws_event_types import (
    ws_message_methods,
    ws_chat_action_start,
    ws_chat_action_end,
    ws_message_types,
    notification_types,
    wsEvent
)

from .chat_types import ChatTypes
from aiohttp_socks import ProxyConnector

from .proxy import ProxyConfig, ProxyPool, ProxyType, ProxyUsage

from .object_types import ObjectType
from .live_types import LiveChannelTypes, LiveJoinRoles, PlaylistItemTypes, PlaylistStatus

__all__ = [
    "LiveChannelTypes", "LiveJoinRoles", "PlaylistItemTypes", "PlaylistStatus",
    "AdministratorsRank", "AttachedObjectTypes", "ChatTypes", "ClientTypes", "CommunityJoinTypes",
    "CommunityModules", "EmbedTypes", "FeatureDays", "Gender", "LeaderboardTypes", "MessageTypes",
    "notification_types", "ObjectType", "PromotionTypes", "ProxyConfig", "ProxyConnector", "ProxyPool",
    "ProxyType", "ProxyUsage", "PurchaseTypes", "QuizMode", "RepairMethod", "Sorting", "Sorting2",
    "StrikeTime", "UploadType", "UsersTypes", "VoiceChatJoinPermissions", "ws_chat_action_end",
    "ws_chat_action_start", "ws_message_methods", "ws_message_types", "wsEvent",
]
