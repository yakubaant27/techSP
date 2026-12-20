from app.businesslogic.errors import NotFoundError
from sqlalchemy.orm import Session

from app.CRUD_logic.library_CRUD import PlaylistLibraryCRUD, ReleaseLibraryCRUD
from app.CRUD_logic.playlist_CRUD import PlaylistCRUD
from app.CRUD_logic.release_CRUD import ReleaseCRUD
from app.CRUD_logic.user_CRUD import UserCRUD

class LibraryLogic:
    def __init__(self, session: Session):
        self.session = session
        self.playlist_library_crud = PlaylistLibraryCRUD(session)
        self.release_library_crud = ReleaseLibraryCRUD(session)
        self.playlist_crud = PlaylistCRUD(session)
        self.release_crud = ReleaseCRUD(session)
        self.user_crud = UserCRUD(session)

    def _check_user(self, user_id: int):
        user = self.user_crud.get_by_id(user_id)
        if user is None or not user.is_active:
            raise NotFoundError("Активный пользователь не найден")

        return user

    def add_playlist(self, user_id: int, playlist_id: int):
        self._check_user(user_id)

        playlist = self.playlist_crud.get_by_id(playlist_id)
        if playlist is None:
            raise NotFoundError("Плейлист не найден")

        if playlist.user_id != user_id and not playlist.is_public:
            raise PermissionError("Нельзя добавить в библиотеку чужой приватный плейлист")

        if self.playlist_library_crud.exists(user_id, playlist_id):
            raise ValueError("Плейлист уже находится в библиотеке")

        try:
            item = self.playlist_library_crud.add(user_id, playlist_id)
            self.session.commit()
            return item

        except Exception:
            self.session.rollback()
            raise

    def remove_playlist(self, user_id: int, playlist_id: int) -> None:
        if not self.playlist_library_crud.exists(user_id, playlist_id):
            raise ValueError("Плейлиста нет в библиотеке")

        try:
            self.playlist_library_crud.remove(user_id, playlist_id)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

    def get_playlists(self, user_id: int):
        self._check_user(user_id)
        return self.playlist_library_crud.get_user_playlists(user_id)

    def add_release(self, user_id: int, release_id: int):
        self._check_user(user_id)

        release = self.release_crud.get_by_id(release_id)
        if release is None or not release.is_available:
            raise NotFoundError("Доступный релиз не найден")

        if self.release_library_crud.exists(user_id, release_id):
            raise ValueError("Релиз уже находится в библиотеке")

        try:
            item = self.release_library_crud.add(user_id, release_id)
            self.session.commit()
            return item

        except Exception:
            self.session.rollback()
            raise

    def remove_release(self, user_id: int, release_id: int) -> None:
        if not self.release_library_crud.exists(user_id, release_id):
            raise ValueError("Релиза нет в библиотеке")

        try:
            self.release_library_crud.remove(user_id, release_id)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

    def get_releases(self, user_id: int):
        self._check_user(user_id)
        return self.release_library_crud.get_user_releases(user_id)
