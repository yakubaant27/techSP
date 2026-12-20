from app.businesslogic.errors import NotFoundError
from sqlalchemy.orm import Session

from app.CRUD_logic.playlist_CRUD import PlaylistCRUD
from app.CRUD_logic.track_CRUD import TrackCRUD
from app.CRUD_logic.user_CRUD import UserCRUD
from app.models.playlist import Playlist

class PlaylistLogic:
    def __init__(self, session: Session):
        self.session = session
        self.playlist_crud = PlaylistCRUD(session)
        self.track_crud = TrackCRUD(session)
        self.user_crud = UserCRUD(session)

    def _get_owned_playlist(self, user_id: int, playlist_id: int) -> Playlist:
        playlist = self.playlist_crud.get_by_id(playlist_id)
        if playlist is None:
            raise NotFoundError("Плейлист не найден")

        if playlist.user_id != user_id:
            raise PermissionError("Нельзя изменять чужой плейлист")

        return playlist

    def create_playlist(self, user_id: int, name: str, description: str | None = None, cover_url: str | None = None, is_public: bool = False) -> Playlist:
        user = self.user_crud.get_by_id(user_id)

        if user is None or not user.is_active:
            raise NotFoundError("Активный пользователь не найден")

        try:
            playlist = Playlist(user_id=user_id, name=name, description=description, cover_url=cover_url, is_public=is_public, is_favorites=False)
            self.playlist_crud.create(playlist)
            self.session.commit()
            self.session.refresh(playlist)

            return playlist

        except Exception:
            self.session.rollback()
            raise

    def get_playlist(self, playlist_id: int) -> Playlist:
        playlist = self.playlist_crud.get_by_id(playlist_id)

        if playlist is None:
            raise NotFoundError("Плейлист не найден")

        return playlist

    def get_user_playlists(self, user_id: int) -> list[Playlist]:
        return self.playlist_crud.get_by_user(user_id)

    def update_playlist(self, user_id: int, playlist_id: int, **fields) -> Playlist:
        playlist = self._get_owned_playlist(user_id, playlist_id)

        try:
            playlist = self.playlist_crud.update(playlist, **fields)
            self.session.commit()
            self.session.refresh(playlist)
            return playlist

        except Exception:
            self.session.rollback()
            raise

    def delete_playlist(self, user_id: int, playlist_id: int) -> None:
        playlist = self._get_owned_playlist(user_id, playlist_id)

        if playlist.is_favorites:
            raise ValueError("Системный плейлист Favorites нельзя удалить")

        try:
            self.playlist_crud.delete(playlist)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

    def add_track(self, user_id: int, playlist_id: int, track_id: int) -> None:
        playlist = self._get_owned_playlist(user_id, playlist_id)

        if playlist.is_favorites:
            raise ValueError("Favorites изменяется через LikeLogic")

        track = self.track_crud.get_by_id(track_id)
        if track is None or not track.is_available:
            raise NotFoundError("Доступный трек не найден")

        if self.playlist_crud.has_track(playlist_id, track_id):
            raise ValueError("Трек уже находится в плейлисте")

        position = len(self.playlist_crud.get_tracks(playlist_id)) + 1

        try:
            self.playlist_crud.add_track(playlist.id, track_id, position)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

    def remove_track(self, user_id: int, playlist_id: int, track_id: int) -> None:
        playlist = self._get_owned_playlist(user_id, playlist_id)

        if playlist.is_favorites:
            raise ValueError("Favorites изменяется через LikeLogic")

        if not self.playlist_crud.has_track(playlist_id, track_id):
            raise ValueError("Трека нет в плейлисте")

        try:
            self.playlist_crud.remove_track(playlist_id, track_id)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

    def get_tracks(self, playlist_id: int):
        self.get_playlist(playlist_id)
        return self.playlist_crud.get_tracks(playlist_id)
