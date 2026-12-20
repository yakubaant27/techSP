from app.businesslogic.errors import NotFoundError
from sqlalchemy.orm import Session

from app.CRUD_logic.artist_CRUD import ArtistCRUD
from app.CRUD_logic.release_CRUD import ReleaseCRUD
from app.models.release import Release

class ReleaseLogic:
    def __init__(self, session: Session):
        self.session = session
        self.release_crud = ReleaseCRUD(session)
        self.artist_crud = ArtistCRUD(session)

    def _get_owned_artist(self, user_id: int, artist_id: int):
        artist = self.artist_crud.get_by_id(artist_id)
        if artist is None:
            raise NotFoundError("Артист не найден")

        if not artist.is_available:
            raise NotFoundError("Артист недоступен")

        if artist.user_id != user_id:
            raise PermissionError("Пользователь не владеет этим профилем артиста")

        return artist

    def create_release(self, user_id: int, artist_id: int, title: str, release_type: str, description: str | None = None, cover_url: str | None = None) -> Release:
        self._get_owned_artist(user_id, artist_id)

        if release_type not in {"Album", "EP", "Single"}:
            raise ValueError("release_type должен быть Album, EP или Single")

        try:
            release = Release(artist_id=artist_id, title=title, description=description, cover_url=cover_url, release_type=release_type)
            self.release_crud.create(release)
            self.session.commit()
            self.session.refresh(release)

            return release

        except Exception:
            self.session.rollback()
            raise

    def get_release(self, release_id: int) -> Release:
        release = self.release_crud.get_by_id(release_id)
        if release is None:
            raise NotFoundError("Релиз не найден")

        if not release.is_available:
            raise NotFoundError("Релиз недоступен")

        return release

    def get_artist_releases(self, artist_id: int) -> list[Release]:
        return [ release
                for release in self.release_crud.get_by_artist(artist_id)
                if release.is_available ]

    def update_release(self, user_id: int, release_id: int, **fields) -> Release:
        release = self.get_release(release_id)
        self._get_owned_artist(user_id, release.artist_id)

        if "release_type" in fields and fields["release_type"] not in {"Album", "EP", "Single"}:
            raise ValueError("release_type должен быть Album, EP или Single")

        try:
            release = self.release_crud.update(release, **fields)
            self.session.commit()
            self.session.refresh(release)

            return release

        except Exception:
            self.session.rollback()
            raise

    def deactivate_release(self, user_id: int, release_id: int) -> Release:
        release = self.get_release(release_id)
        self._get_owned_artist(user_id, release.artist_id)

        try:
            release = self.release_crud.deactivate(release)
            self.session.commit()

            return release

        except Exception:
            self.session.rollback()
            raise
