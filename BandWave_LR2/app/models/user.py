from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.artist import Artist
    from app.models.like import Like
    from app.models.playlist import Playlist
    from app.models.release_comment import ReleaseComment
    from app.models.release_comment_like import ReleaseCommentLike
    from app.models.subscription import Subscription
    from app.models.track_comment import TrackComment
    from app.models.track_comment_like import TrackCommentLike
    from app.models.track_listen_history import TrackListenHistory
    from app.models.user_playlist_library import UserPlaylistLibrary
    from app.models.user_release_library import UserReleaseLibrary

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    nickname: Mapped[str] = mapped_column(String(50), nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    artists: Mapped[list[Artist]] = relationship(back_populates="user")
    playlists: Mapped[list[Playlist]] = relationship(back_populates="user")
    likes: Mapped[list[Like]] = relationship(back_populates="user")
    subscriptions: Mapped[list[Subscription]] = relationship(back_populates="user")
    listen_history: Mapped[list[TrackListenHistory]] = relationship(back_populates="user", passive_deletes=True)
    track_comments: Mapped[list[TrackComment]] = relationship(back_populates="user")
    track_comment_likes: Mapped[list[TrackCommentLike]] = relationship(back_populates="user")
    release_comments: Mapped[list[ReleaseComment]] = relationship(back_populates="user")
    release_comment_likes: Mapped[list[ReleaseCommentLike]] = relationship(back_populates="user")
    playlist_library_items: Mapped[list[UserPlaylistLibrary]] = relationship(back_populates="user")
    release_library_items: Mapped[list[UserReleaseLibrary]] = relationship(back_populates="user")
