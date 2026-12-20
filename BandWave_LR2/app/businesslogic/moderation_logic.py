from sqlalchemy.orm import Session

from app.CRUD_logic.artist_CRUD import ArtistCRUD
from app.CRUD_logic.release_CRUD import ReleaseCRUD
from app.CRUD_logic.track_CRUD import TrackCRUD
from app.businesslogic.errors import NotFoundError


class ModerationLogic:
    def __init__(self, session: Session):
        self.session = session
        self.artists = ArtistCRUD(session)
        self.releases = ReleaseCRUD(session)
        self.tracks = TrackCRUD(session)

    def hide_artist(self, artist_id: int):
        artist = self.artists.get_by_id(artist_id)
        if artist is None:
            raise NotFoundError("Объект не найден")
        try:
            self.artists.deactivate(artist)
            self.session.commit()
            self.session.refresh(artist)
            return artist
        except Exception:
            self.session.rollback()
            raise

    def hide_release(self, release_id: int):
        release = self.releases.get_by_id(release_id)
        if release is None:
            raise NotFoundError("Объект не найден")
        try:
            self.releases.deactivate(release)
            self.session.commit()
            self.session.refresh(release)
            return release
        except Exception:
            self.session.rollback()
            raise

    def hide_track(self, track_id: int):
        track = self.tracks.get_by_id(track_id)
        if track is None:
            raise NotFoundError("Объект не найден")
        try:
            self.tracks.deactivate(track)
            release = self.releases.get_by_id(track.release_id)
            if (release is not None and release.release_type == "Single"
                    and not self.tracks.has_active_in_release(release.id)):
                self.releases.deactivate(release)
            self.session.commit()
            self.session.refresh(track)
            return track
        except Exception:
            self.session.rollback()
            raise
