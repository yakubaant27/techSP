from app.businesslogic.errors import NotFoundError
from sqlalchemy.orm import Session

from app.CRUD_logic.listen_history_CRUD import ListenHistoryCRUD
from app.CRUD_logic.track_CRUD import TrackCRUD
from app.CRUD_logic.user_CRUD import UserCRUD
from app.models.track_listen_history import TrackListenHistory

class ListenHistoryLogic:
    def __init__(self, session: Session):
        self.session = session
        self.history_crud = ListenHistoryCRUD(session)
        self.track_crud = TrackCRUD(session)
        self.user_crud = UserCRUD(session)

    def record_listen(self, track_id: int, listened_seconds: int, user_id: int | None = None) -> TrackListenHistory | None:
        track = self.track_crud.get_by_id(track_id)
        if track is None or not track.is_available:
            raise NotFoundError("Доступный трек не найден")

        if user_id is not None:
            user = self.user_crud.get_by_id(user_id)

            if user is None or not user.is_active:
                raise NotFoundError("Активный пользователь не найден")

        if listened_seconds < 0:
            raise ValueError("Количество прослушанных секунд не может быть отрицательным")

        if track.duration is not None and listened_seconds > track.duration:
            raise ValueError("Количество прослушанных секунд не может превышать длительность трека")

        if listened_seconds * 2 < track.duration:
            return None

        try:
            history_item = TrackListenHistory(user_id=user_id, track_id=track_id, listened_seconds=listened_seconds)
            self.history_crud.create(history_item)
            self.session.commit()
            self.session.refresh(history_item)

            return history_item

        except Exception:
            self.session.rollback()
            raise

    def get_user_history(self, user_id: int):
        if self.user_crud.get_by_id(user_id) is None:
            raise NotFoundError("Пользователь не найден")

        return self.history_crud.get_user_history(user_id)

    def get_track_listen_count(self, track_id: int) -> int:
        if self.track_crud.get_by_id(track_id) is None:
            raise NotFoundError("Трек не найден")

        return self.history_crud.count_track_listens(track_id)

    def get_track_history(self, track_id: int):
        if self.track_crud.get_by_id(track_id) is None:
            raise NotFoundError("Трек не найден")

        return self.history_crud.get_track_history(track_id)
