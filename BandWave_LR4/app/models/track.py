from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.like import Like
    from app.models.playlist_track import PlaylistTrack
    from app.models.release import Release
    from app.models.track_comment import TrackComment
    from app.models.track_genre import TrackGenre
    from app.models.track_listen_history import TrackListenHistory

class Track(Base):
    __tablename__ = "tracks"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    release_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("releases.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    audio_url: Mapped[str] = mapped_column(String(500), nullable=False)
    cover_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    duration: Mapped[int] = mapped_column(Integer, nullable=False)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    release: Mapped[Release] = relationship(back_populates="tracks")
    track_genres: Mapped[list[TrackGenre]] = relationship(back_populates="track")
    playlist_tracks: Mapped[list[PlaylistTrack]] = relationship(back_populates="track")
    likes: Mapped[list[Like]] = relationship(back_populates="track")
    listen_history: Mapped[list[TrackListenHistory]] = relationship(back_populates="track", passive_deletes=True)
    comments: Mapped[list[TrackComment]] = relationship(back_populates="track")
