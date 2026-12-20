from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.genre import Genre
    from app.models.track import Track

class TrackGenre(Base):
    __tablename__ = "track_genres"

    track_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tracks.id"), primary_key=True)
    genre_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("genres.id", ondelete="CASCADE"), primary_key=True)
    track: Mapped[Track] = relationship(back_populates="track_genres")
    genre: Mapped[Genre] = relationship(back_populates="track_genres")
