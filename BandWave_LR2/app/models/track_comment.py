from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.track import Track
    from app.models.track_comment_like import TrackCommentLike
    from app.models.user import User

class TrackComment(Base):
    __tablename__ = "track_comments"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    track_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tracks.id"), nullable=False)
    parent_comment_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("track_comments.id", ondelete="CASCADE"), nullable=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    user: Mapped[User] = relationship(back_populates="track_comments")
    track: Mapped[Track] = relationship(back_populates="comments")
    parent: Mapped[TrackComment | None] = relationship(remote_side="TrackComment.id", back_populates="replies")
    replies: Mapped[list[TrackComment]] = relationship(back_populates="parent", passive_deletes=True)
    likes: Mapped[list[TrackCommentLike]] = relationship(back_populates="comment", passive_deletes=True)
