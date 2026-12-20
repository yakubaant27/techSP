from app.businesslogic.errors import NotFoundError
from sqlalchemy.orm import Session

from app.CRUD_logic.like_CRUD import LikeCRUD
from app.CRUD_logic.playlist_CRUD import PlaylistCRUD
from app.CRUD_logic.track_CRUD import TrackCRUD
from app.CRUD_logic.user_CRUD import UserCRUD

class LikeLogic:
    def __init__(self, session: Session):
        self.session = session
        self.like_crud = LikeCRUD(session)
        self.playlist_crud = PlaylistCRUD(session)
        self.track_crud = TrackCRUD(session)
        self.user_crud = UserCRUD(session)

    def like_track(self, user_id: int, track_id: int):
        user = self.user_crud.get_by_id(user_id)
        if user is None or not user.is_active:
            raise NotFoundError("Активный пользователь не найден")

        track = self.track_crud.get_by_id(track_id)
        if track is None or not track.is_available:
            raise NotFoundError("Доступный трек не найден")

        if self.like_crud.exists(user_id, track_id):
            raise ValueError("Пользователь уже поставил лайк этому треку")

        favorites = self.playlist_crud.get_favorites_by_user(user_id)
        if favorites is None:
            raise ValueError("У пользователя отсутствует системный плейлист Favorites")

        try:
            like = self.like_crud.create(user_id, track_id)

            if not self.playlist_crud.has_track(favorites.id, track_id):
                position = len(self.playlist_crud.get_tracks(favorites.id)) + 1
                self.playlist_crud.add_track(favorites.id, track_id, position)

            self.session.commit()

            return like

        except Exception:
            self.session.rollback()
            raise

    def unlike_track(self, user_id: int, track_id: int) -> None:
        if not self.like_crud.exists(user_id, track_id):
            raise ValueError("Пользователь не ставил лайк этому треку")

        favorites = self.playlist_crud.get_favorites_by_user(user_id)
        if favorites is None:
            raise ValueError("У пользователя отсутствует системный плейлист Favorites")

        try:
            self.like_crud.delete(user_id, track_id)

            if self.playlist_crud.has_track(favorites.id, track_id):
                self.playlist_crud.remove_track(favorites.id, track_id)

            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

    def is_liked(self, user_id: int, track_id: int) -> bool:
        return self.like_crud.exists(user_id, track_id)

    def get_liked_tracks(self, user_id: int):
        return self.like_crud.get_liked_tracks(user_id)
