from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.like import Like
from app.models.track import Track

class LikeCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, user_id: int, track_id: int) -> Like:
        like = Like(user_id = user_id, track_id = track_id)
        self.session.add(like)
        self.session.flush()

        return like

    def get(self, user_id: int, track_id: int) -> Like | None:
        return self.session.get(Like, (user_id, track_id))

    def exists(self, user_id: int, track_id: int) -> bool:
        return self.get(user_id, track_id) is not None

    def delete(self, user_id: int, track_id: int) -> None:
        like = self.get(user_id, track_id)

        if like is not None:
            self.session.delete(like)
            self.session.flush()

    def get_user_likes(self, user_id: int) -> list[Like]:
        stmt = select(Like).where(Like.user_id == user_id).order_by(Like.created_at.desc())
        return list(self.session.scalars(stmt).all())

    def get_liked_tracks(self, user_id: int) -> list[Track]:
        stmt = (select(Track).join(Like, Like.track_id == Track.id).where(Like.user_id == user_id).order_by(Like.created_at.desc()))

        return list(self.session.scalars(stmt).all())
