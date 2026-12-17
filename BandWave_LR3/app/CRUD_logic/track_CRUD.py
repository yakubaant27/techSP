from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.genre import Genre
from app.models.track import Track
from app.models.track_genre import TrackGenre

class TrackCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, track: Track) -> Track:
        self.session.add(track)
        self.session.flush()

        return track

    def get_by_id(self, track_id: int) -> Track | None:
        return self.session.get(Track, track_id)

    def get_by_release(self, release_id: int) -> list[Track]:
        stmt = select(Track).where(Track.release_id == release_id).order_by(Track.position, Track.id)

        return list(self.session.scalars(stmt).all())

    def get_all(self) -> list[Track]:
        return list(self.session.scalars(select(Track).order_by(Track.id)).all())

    def update(self, track: Track, **fields) -> Track:
        allowed_fields = {"title", "audio_url", "cover_url", "position", "duration"}

        for field, value in fields.items():
            if field not in allowed_fields:
                raise ValueError(f"Поле {field} нельзя изменять через TrackCRUD.update")
            setattr(track, field, value)
        self.session.flush()

        return track

    def deactivate(self, track: Track) -> Track:
        track.is_available = False
        self.session.flush()

        return track

    def activate(self, track: Track) -> Track:
        track.is_available = True
        self.session.flush()

        return track

    def add_genre(self, track_id: int, genre_id: int) -> TrackGenre:
        track_genre = TrackGenre(track_id=track_id, genre_id=genre_id)
        self.session.add(track_genre)
        self.session.flush()

        return track_genre

    def remove_genre(self, track_id: int, genre_id: int) -> None:
        track_genre = self.session.get(TrackGenre, (track_id, genre_id))

        if track_genre is not None:
            self.session.delete(track_genre)
            self.session.flush()

    def has_active_in_release(self, release_id: int, exclude_track_id: int | None = None) -> bool:
        stmt = select(Track.id).where(
            Track.release_id == release_id, Track.is_available.is_(True)
        )
        if exclude_track_id is not None:
            stmt = stmt.where(Track.id != exclude_track_id)
        return self.session.scalar(stmt.limit(1)) is not None

    def get_genres(self, track_id: int) -> list[Genre]:
        stmt = (select(Genre).join(TrackGenre, TrackGenre.genre_id == Genre.id).where(TrackGenre.track_id == track_id).order_by(Genre.name))

        return list(self.session.scalars(stmt).all())
