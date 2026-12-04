"""Los valores de las salas en vivo (voz, vídeo y proyección), los mismos que usa la app de AltAmino."""


class LiveChannelTypes:
    """El tipo de sala de un chat (t=108 channelType)."""
    NONE: int = 0
    AUDIO: int = 1
    AVATAR: int = 3
    VIDEO: int = 4
    SCREENING_ROOM: int = 5


class LiveJoinRoles:
    """Cómo se está en la sala (t=112 joinRole)."""
    GUEST: int = 0
    PRESENTER: int = 1
    AUDIENCE: int = 2
    GUEST_AUDIENCE: int = 3


class PlaylistStatus:
    """El estado del vídeo actual de la lista de la sala de proyección (currentItemStatus)."""
    READY: int = 1
    PLAYING: int = 2
    PAUSED: int = 3


class PlaylistItemTypes:
    """De dónde sale cada elemento de la lista de la sala de proyección."""
    LOCAL_VIDEO: int = 1
    YOUTUBE: int = 2
    LOCAL_MUSIC: int = 3
