from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.release_comment import ReleaseComment
from app.models.release_comment_like import ReleaseCommentLike
from app.models.track_comment import TrackComment
from app.models.track_comment_like import TrackCommentLike

class TrackCommentCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, comment: TrackComment) -> TrackComment:
        self.session.add(comment)
        self.session.flush()

        return comment

    def get_by_id(self, comment_id: int) -> TrackComment | None:
        return self.session.get(TrackComment, comment_id)

    def get_by_track(self, track_id: int) -> list[TrackComment]:
        stmt = select(TrackComment).where(TrackComment.track_id == track_id).order_by(TrackComment.created_at)

        return list(self.session.scalars(stmt).all())

    def update_text(self, comment: TrackComment, text: str) -> TrackComment:
        comment.text = text
        self.session.flush()

        return comment

    def delete(self, comment: TrackComment) -> None:
        self.session.delete(comment)
        self.session.flush()

class TrackCommentLikeCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, user_id: int, comment_id: int) -> TrackCommentLike:
        like = TrackCommentLike(user_id=user_id, comment_id=comment_id)
        self.session.add(like)
        self.session.flush()

        return like

    def exists(self, user_id: int, comment_id: int) -> bool:
        return self.session.get(TrackCommentLike, (user_id, comment_id)) is not None

    def delete(self, user_id: int, comment_id: int) -> None:
        like = self.session.get(TrackCommentLike, (user_id, comment_id))

        if like is not None:
            self.session.delete(like)
            self.session.flush()

class ReleaseCommentCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, comment: ReleaseComment) -> ReleaseComment:
        self.session.add(comment)
        self.session.flush()

        return comment

    def get_by_id(self, comment_id: int) -> ReleaseComment | None:
        return self.session.get(ReleaseComment, comment_id)

    def get_by_release(self, release_id: int) -> list[ReleaseComment]:
        stmt = select(ReleaseComment).where(ReleaseComment.release_id == release_id).order_by(ReleaseComment.created_at)

        return list(self.session.scalars(stmt).all())

    def update_text(self, comment: ReleaseComment, text: str) -> ReleaseComment:
        comment.text = text
        self.session.flush()

        return comment

    def delete(self, comment: ReleaseComment) -> None:
        self.session.delete(comment)
        self.session.flush()

class ReleaseCommentLikeCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, user_id: int, comment_id: int) -> ReleaseCommentLike:
        like = ReleaseCommentLike(user_id=user_id, comment_id=comment_id)
        self.session.add(like)
        self.session.flush()

        return like

    def exists(self, user_id: int, comment_id: int) -> bool:
        return self.session.get(ReleaseCommentLike, (user_id, comment_id)) is not None

    def delete(self, user_id: int, comment_id: int) -> None:
        like = self.session.get(ReleaseCommentLike, (user_id, comment_id))

        if like is not None:
            self.session.delete(like)
            self.session.flush()
