from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.track_listen_history import TrackListenHistory

class ListenHistoryCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, history_item: TrackListenHistory) -> TrackListenHistory:
        self.session.add(history_item)
        self.session.flush()

        return history_item

    def get_by_id(self, history_id: int) -> TrackListenHistory | None:
        return self.session.get(TrackListenHistory, history_id)

    def get_user_history(self, user_id: int) -> list[TrackListenHistory]:
        stmt = (select(TrackListenHistory).where(TrackListenHistory.user_id == user_id).order_by(TrackListenHistory.listened_at.desc()))

        return list(self.session.scalars(stmt).all())

    def get_track_history(self, track_id: int) -> list[TrackListenHistory]:
        stmt = (select(TrackListenHistory).where(TrackListenHistory.track_id == track_id).order_by(TrackListenHistory.listened_at.desc()))

        return list(self.session.scalars(stmt).all())

    def count_track_listens(self, track_id: int) -> int:
        stmt = (select(func.count(TrackListenHistory.id)).where(TrackListenHistory.track_id == track_id))

        return int(self.session.scalar(stmt) or 0)
