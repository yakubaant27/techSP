from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.track import Track
    from app.models.user import User

class TrackListenHistory(Base):
    __tablename__ = "track_listen_history"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(BigInteger,ForeignKey("users.id", ondelete="SET NULL"),nullable=True)
    track_id: Mapped[int] = mapped_column(BigInteger,ForeignKey("tracks.id", ondelete="CASCADE"),nullable=False)
    listened_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    listened_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    user: Mapped[User | None] = relationship(back_populates="listen_history")
    track: Mapped[Track] = relationship(back_populates="listen_history")
