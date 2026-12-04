
from typing import Any, Optional
from .base_object import BaseObject

class UserProfile(BaseObject):
    #los nombres de antes (avisan y se quitan en la 2.0)
    _ALIAS = {
        "account_membership_status": "accountMembershipStatus",
        "amino_id": "aminoId",
        "blogs_count": "blogsCount",
        "comments_count": "commentsCount",
        "consecutive_check_in_days": "consecutiveCheckInDays",
        "created_time": "createdTime",
        "following_status": "followingStatus",
        "is_global": "isGlobal",
        "is_nickname_verified": "isNicknameVerified",
        "items_count": "itemsCount",
        "joined_count": "joinedCount",
        "media_list": "mediaList",
        "members_count": "membersCount",
        "membership_status": "membershipStatus",
        "modified_time": "modifiedTime",
        "mood_sticker": "moodSticker",
        "notification_subscription_status": "notificationSubscriptionStatus",
        "online_status": "onlineStatus",
        "posts_count": "postsCount",
        "push_enabled": "pushEnabled",
        "stories_count": "storiesCount",
    }

    def __init__(self, data: dict[str, Any]):
        super().__init__(data)
        data = data or {}
        if data.get("userProfile") is not None: data=data.get("userProfile", {})

        self.status = data.get("status")
        self.moodSticker = data.get("moodSticker")
        self.itemsCount = data.get("itemsCount")
        self.consecutiveCheckInDays = data.get("consecutiveCheckInDays")
        self.userId = data.get("uid")
        self.modifiedTime = data.get("modifiedTime")
        self.followingStatus = data.get("followingStatus")
        self.onlineStatus = data.get("onlineStatus")
        self.accountMembershipStatus = data.get("accountMembershipStatus")
        self.isGlobal = data.get("isGlobal")
        self.reputation = data.get("reputation")
        self.postsCount = data.get("postsCount")
        self.membersCount = data.get("membersCount")
        self.nickname  = data.get("nickname")
        self.mediaList = data.get("mediaList")
        self.icon = data.get("icon")
        self.isNicknameVerified = data.get("isNicknameVerified")
        self.mood = data.get("mood")
        self.level = data.get("level")
        self.notificationSubscriptionStatus = data.get("notificationSubscriptionStatus")
        self.pushEnabled = data.get("pushEnabled")
        self.membershipStatus = data.get("membershipStatus")
        self.content = data.get("content")
        self.joinedCount = data.get("joinedCount")
        self.role = data.get("role")
        self.commentsCount = data.get("commentsCount")
        self.aminoId = data.get("aminoId", "")
        self.comId = data.get("ndcId")
        self.createdTime = data.get("createdTime")
        self.extensions = data.get("extensions")
        self.storiesCount = data.get("storiesCount")
        self.blogsCount = data.get("blogsCount")
