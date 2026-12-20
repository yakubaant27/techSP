from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.genre import Genre

class GenreCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, genre: Genre) -> Genre:
        self.session.add(genre)
        self.session.flush()
        return genre

    def get_by_id(self, genre_id: int) -> Genre | None:
        return self.session.get(Genre, genre_id)

    def get_by_name(self, name: str) -> Genre | None:
        return self.session.scalar(select(Genre).where(Genre.name == name))

    def get_all(self) -> list[Genre]:
        return list(self.session.scalars(select(Genre).order_by(Genre.name)).all())

    def update(self, genre: Genre, **fields) -> Genre:
        allowed_fields = {"name", "description"}

        for field, value in fields.items():
            if field not in allowed_fields:
                raise ValueError(f"Поле {field} нельзя изменять через GenreCRUD.update")
            setattr(genre, field, value)
        self.session.flush()

        return genre

    def delete(self, genre: Genre) -> None:
        self.session.delete(genre)
        self.session.flush()
