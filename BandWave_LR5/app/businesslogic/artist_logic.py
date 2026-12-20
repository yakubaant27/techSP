from app.businesslogic.errors import NotFoundError
from sqlalchemy.orm import Session

from app.CRUD_logic.artist_CRUD import ArtistCRUD
from app.CRUD_logic.user_CRUD import UserCRUD
from app.models.artist import Artist

class ArtistLogic:
    def __init__(self, session: Session):
        self.session = session
        self.artist_crud = ArtistCRUD(session)
        self.user_crud = UserCRUD(session)

    def create_artist(self, user_id: int, artist_name: str, bio: str | None = None, cover_url: str | None = None) -> Artist:
        user = self.user_crud.get_by_id(user_id)
        if user is None or not user.is_active:
            raise NotFoundError("Активный пользователь не найден")

        try:
            artist = Artist(user_id=user_id, artist_name=artist_name, bio=bio, cover_url=cover_url)

            self.artist_crud.create(artist)
            self.session.commit()
            self.session.refresh(artist)
            return artist

        except Exception:
            self.session.rollback()
            raise

    def get_artist(self, artist_id: int) -> Artist:
        artist = self.artist_crud.get_by_id(artist_id)
        if artist is None:
            raise NotFoundError("Артист не найден")

        if not artist.is_available:
            raise NotFoundError("Артист недоступен")

        return artist

    def get_user_artists(self, user_id: int) -> list[Artist]:
        return [ artist
                for artist in self.artist_crud.get_by_user(user_id)
                if artist.is_available ]

    def update_artist(self, user_id: int, artist_id: int, **fields) -> Artist:
        artist = self.get_artist(artist_id)
        if artist.user_id != user_id:
            raise PermissionError("Нельзя редактировать чужой профиль артиста")

        try:
            artist = self.artist_crud.update(artist, **fields)
            self.session.commit()
            self.session.refresh(artist)

            return artist

        except Exception:
            self.session.rollback()
            raise

    def deactivate_artist(self, user_id: int, artist_id: int) -> Artist:
        artist = self.get_artist(artist_id)
        if artist.user_id != user_id:
            raise PermissionError("Нельзя деактивировать чужой профиль артиста")

        try:
            artist = self.artist_crud.deactivate(artist)
            self.session.commit()

            return artist

        except Exception:
            self.session.rollback()
            raise
