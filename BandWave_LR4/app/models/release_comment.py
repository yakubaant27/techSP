from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.release import Release
    from app.models.release_comment_like import ReleaseCommentLike
    from app.models.user import User

class ReleaseComment(Base):
    __tablename__ = "release_comments"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    release_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("releases.id"), nullable=False)
    parent_comment_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("release_comments.id", ondelete="CASCADE"), nullable=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    user: Mapped[User] = relationship(back_populates="release_comments")
    release: Mapped[Release] = relationship(back_populates="comments")
    parent: Mapped[ReleaseComment | None] = relationship(remote_side="ReleaseComment.id", back_populates="replies")
    replies: Mapped[list[ReleaseComment]] = relationship(back_populates="parent", passive_deletes=True)
    likes: Mapped[list[ReleaseCommentLike]] = relationship(back_populates="comment", passive_deletes=True)
