from app.businesslogic.errors import NotFoundError
from sqlalchemy.orm import Session

from app.CRUD_logic.genre_CRUD import GenreCRUD
from app.models.genre import Genre

class GenreLogic:
    def __init__(self, session: Session):
        self.session = session
        self.genre_crud = GenreCRUD(session)

    def create_genre(self, name: str, description: str | None = None) -> Genre:
        if self.genre_crud.get_by_name(name) is not None:
            raise ValueError("Жанр с таким названием уже существует")

        try:
            genre = Genre(name=name, description=description)
            self.genre_crud.create(genre)
            self.session.commit()
            self.session.refresh(genre)

            return genre

        except Exception:
            self.session.rollback()
            raise

    def get_genre(self, genre_id: int) -> Genre:
        genre = self.genre_crud.get_by_id(genre_id)
        if genre is None:
            raise NotFoundError("Жанр не найден")

        return genre

    def get_all_genres(self) -> list[Genre]:
        return self.genre_crud.get_all()

    def update_genre(self, genre_id: int, **fields) -> Genre:
        genre = self.get_genre(genre_id)

        if "name" in fields:
            existing = self.genre_crud.get_by_name(fields["name"])

            if existing is not None and existing.id != genre.id:
                raise ValueError("Жанр с таким названием уже существует")

        try:
            genre = self.genre_crud.update(genre, **fields)
            self.session.commit()
            self.session.refresh(genre)

            return genre

        except Exception:
            self.session.rollback()
            raise

    def delete_genre(self, genre_id: int) -> None:
        genre = self.get_genre(genre_id)

        try:
            self.genre_crud.delete(genre)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise
