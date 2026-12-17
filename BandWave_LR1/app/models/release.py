from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.artist import Artist
    from app.models.release_comment import ReleaseComment
    from app.models.track import Track
    from app.models.user_release_library import UserReleaseLibrary

class Release(Base):
    __tablename__ = "releases"
    __table_args__ = (CheckConstraint("release_type IN ('Album', 'EP', 'Single')", name="ck_releases_release_type"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    artist_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("artists.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    release_type: Mapped[str] = mapped_column(String(20), nullable=False)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    artist: Mapped[Artist] = relationship(back_populates="releases")
    tracks: Mapped[list[Track]] = relationship(back_populates="release")
    comments: Mapped[list[ReleaseComment]] = relationship(back_populates="release")
    library_items: Mapped[list[UserReleaseLibrary]] = relationship(back_populates="release")
