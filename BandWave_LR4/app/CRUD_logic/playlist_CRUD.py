from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.playlist import Playlist
from app.models.playlist_track import PlaylistTrack
from app.models.track import Track

class PlaylistCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, playlist: Playlist) -> Playlist:
        self.session.add(playlist)
        self.session.flush()

        return playlist

    def get_by_id(self, playlist_id: int) -> Playlist | None:
        return self.session.get(Playlist, playlist_id)

    def get_by_user(self, user_id: int) -> list[Playlist]:
        stmt = select(Playlist).where(Playlist.user_id == user_id).order_by(Playlist.id)

        return list(self.session.scalars(stmt).all())

    def get_favorites_by_user(self, user_id: int) -> Playlist | None:
        stmt = select(Playlist).where(Playlist.user_id == user_id, Playlist.is_favorites.is_(True))

        return self.session.scalar(stmt)

    def update(self, playlist: Playlist, **fields) -> Playlist:
        allowed_fields = {"name", "description", "cover_url", "is_public"}

        for field, value in fields.items():
            if field not in allowed_fields:
                raise ValueError(f"Поле {field} нельзя изменять через PlaylistCRUD.update")
            setattr(playlist, field, value)
        self.session.flush()

        return playlist

    def delete(self, playlist: Playlist) -> None:
        self.session.delete(playlist)
        self.session.flush()

    def add_track(self, playlist_id: int, track_id: int, position: int) -> PlaylistTrack:
        playlist_track = PlaylistTrack(playlist_id=playlist_id, track_id=track_id, position=position)
        self.session.add(playlist_track)
        self.session.flush()

        return playlist_track

    def remove_track(self, playlist_id: int, track_id: int) -> None:
        playlist_track = self.session.get(PlaylistTrack, (playlist_id, track_id))

        if playlist_track is not None:
            self.session.delete(playlist_track)
            self.session.flush()

    def get_tracks(self, playlist_id: int) -> list[Track]:
        stmt = (select(Track).join(PlaylistTrack, PlaylistTrack.track_id == Track.id)
            .where(PlaylistTrack.playlist_id == playlist_id).order_by(PlaylistTrack.position))

        return list(self.session.scalars(stmt).all())

    def has_track(self, playlist_id: int, track_id: int) -> bool:
        return self.session.get(PlaylistTrack, (playlist_id, track_id)) is not None
