from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(ResponseDTO):
    access_token: str
    token_type: str


class UserResponse(ResponseDTO):
    id: int
    username: str
    email: str
    nickname: str
    avatar_url: str | None
    description: str | None
    is_active: bool
    created_at: datetime


class AdminResponse(ResponseDTO):
    id: int
    email: str
    name: str
    can_create_admins: bool
    created_at: datetime


class ArtistResponse(ResponseDTO):
    id: int
    user_id: int
    artist_name: str
    bio: str | None
    cover_url: str | None
    is_available: bool
    created_at: datetime


class ReleaseResponse(ResponseDTO):
    id: int
    artist_id: int
    title: str
    description: str | None
    cover_url: str | None
    release_type: str
    is_available: bool
    created_at: datetime


class TrackResponse(ResponseDTO):
    id: int
    release_id: int
    title: str
    audio_url: str
    cover_url: str | None
    position: int
    duration: int
    is_available: bool
    created_at: datetime


class GenreResponse(ResponseDTO):
    id: int
    name: str
    description: str | None


class PlaylistResponse(ResponseDTO):
    id: int
    user_id: int
    name: str
    description: str | None
    cover_url: str | None
    is_public: bool
    is_favorites: bool
    created_at: datetime


class TrackCommentResponse(ResponseDTO):
    id: int
    user_id: int
    track_id: int
    parent_comment_id: int | None
    text: str
    created_at: datetime
    updated_at: datetime


class ReleaseCommentResponse(ResponseDTO):
    id: int
    user_id: int
    release_id: int
    parent_comment_id: int | None
    text: str
    created_at: datetime
    updated_at: datetime


class ListenHistoryResponse(ResponseDTO):
    id: int
    user_id: int | None
    track_id: int
    listened_at: datetime
    listened_seconds: int


class RecommendedTrackResponse(ResponseDTO):
    track: TrackResponse
    artist_name: str
    release_title: str
    score: float
    reason: str


class RecommendationsResponse(ResponseDTO):
    user_id: int
    request_id: str
    items: list[RecommendedTrackResponse]
