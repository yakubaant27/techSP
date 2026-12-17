from app.businesslogic.errors import NotFoundError
from sqlalchemy.orm import Session

from app.CRUD_logic.artist_CRUD import ArtistCRUD
from app.CRUD_logic.genre_CRUD import GenreCRUD
from app.CRUD_logic.release_CRUD import ReleaseCRUD
from app.CRUD_logic.track_CRUD import TrackCRUD
from app.models.track import Track

class TrackLogic:
    def __init__(self, session: Session):
        self.session = session
        self.track_crud = TrackCRUD(session)
        self.release_crud = ReleaseCRUD(session)
        self.artist_crud = ArtistCRUD(session)
        self.genre_crud = GenreCRUD(session)

    def _check_release_owner(self, user_id: int, release_id: int):
        release = self.release_crud.get_by_id(release_id)
        if release is None:
            raise NotFoundError("Релиз не найден")

        if not release.is_available:
            raise NotFoundError("Релиз недоступен")

        artist = self.artist_crud.get_by_id(release.artist_id)
        if artist is None or not artist.is_available:
            raise NotFoundError("Артист недоступен")

        if artist.user_id != user_id:
            raise PermissionError("Пользователь не владеет этим релизом")

        return release

    def create_track(self, user_id: int, release_id: int, title: str, audio_url: str, position: int, duration: int, cover_url: str | None = None) -> Track:
        release = self._check_release_owner(user_id, release_id)
        if release.release_type == "Single" and self.track_crud.has_active_in_release(release_id):
            raise ValueError("Релиз Single может содержать только один активный трек")

        if position < 1:
            raise ValueError("Позиция трека должна быть положительной")

        if duration <= 0:
            raise ValueError("Длительность трека должна быть положительной")

        try:
            track = Track(release_id=release_id, title=title, audio_url=audio_url, cover_url=cover_url, position=position, duration=duration)
            self.track_crud.create(track)
            self.session.commit()
            self.session.refresh(track)

            return track

        except Exception:
            self.session.rollback()
            raise

    def get_track(self, track_id: int) -> Track:
        track = self.track_crud.get_by_id(track_id)
        if track is None:
            raise NotFoundError("Трек не найден")

        if not track.is_available:
            raise NotFoundError("Трек недоступен")

        return track

    def get_release_tracks(self, release_id: int) -> list[Track]:
        return [ track
                for track in self.track_crud.get_by_release(release_id)
                if track.is_available ]

    def update_track(self, user_id: int, track_id: int, **fields) -> Track:
        track = self.get_track(track_id)
        self._check_release_owner(user_id, track.release_id)

        if "position" in fields and fields["position"] < 1:
            raise ValueError("Позиция трека должна быть положительной")

        if "duration" in fields and fields["duration"] <= 0:
            raise ValueError("Длительность трека должна быть положительной")

        try:
            track = self.track_crud.update(track, **fields)
            self.session.commit()
            self.session.refresh(track)
            return track

        except Exception:
            self.session.rollback()
            raise

    def deactivate_track(self, user_id: int, track_id: int) -> Track:
        track = self.get_track(track_id)
        release = self._check_release_owner(user_id, track.release_id)

        try:
            track = self.track_crud.deactivate(track)
            if release.release_type == "Single" and not self.track_crud.has_active_in_release(release.id):
                self.release_crud.deactivate(release)
            self.session.commit()

            return track

        except Exception:
            self.session.rollback()
            raise

    def add_genre(self, user_id: int, track_id: int, genre_id: int):
        track = self.get_track(track_id)
        self._check_release_owner(user_id, track.release_id)

        genre = self.genre_crud.get_by_id(genre_id)
        if genre is None:
            raise NotFoundError("Жанр не найден")

        if any(item.id == genre_id for item in self.track_crud.get_genres(track_id)):
            raise ValueError("Этот жанр уже назначен треку")

        try:
            relation = self.track_crud.add_genre(track_id, genre_id)
            self.session.commit()

            return relation

        except Exception:
            self.session.rollback()
            raise

    def remove_genre(self, user_id: int, track_id: int, genre_id: int) -> None:
        track = self.get_track(track_id)
        self._check_release_owner(user_id, track.release_id)

        if not any(item.id == genre_id for item in self.track_crud.get_genres(track_id)):
            raise ValueError("У трека нет такого жанра")

        try:
            self.track_crud.remove_genre(track_id, genre_id)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

    def get_genres(self, track_id: int):
        self.get_track(track_id)

        return self.track_crud.get_genres(track_id)
