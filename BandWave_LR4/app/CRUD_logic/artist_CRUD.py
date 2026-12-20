from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.artist import Artist

class ArtistCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, artist: Artist) -> Artist:
        self.session.add(artist)
        self.session.flush()

        return artist

    def get_by_id(self, artist_id: int) -> Artist | None:
        return self.session.get(Artist, artist_id)

    def get_by_user(self, user_id: int) -> list[Artist]:
        stmt = select(Artist).where(Artist.user_id == user_id).order_by(Artist.id)

        return list(self.session.scalars(stmt).all())

    def get_all(self) -> list[Artist]:
        return list(self.session.scalars(select(Artist).order_by(Artist.id)).all())

    def update(self, artist: Artist, **fields) -> Artist:
        allowed_fields = {"artist_name", "bio", "cover_url"}

        for field, value in fields.items():
            if field not in allowed_fields:
                raise ValueError(f"Поле {field} нельзя изменять через ArtistCRUD.update")
            setattr(artist, field, value)
        self.session.flush()

        return artist

    def deactivate(self, artist: Artist) -> Artist:
        artist.is_available = False
        self.session.flush()

        return artist

    def activate(self, artist: Artist) -> Artist:
        artist.is_available = True
        self.session.flush()

        return artist
