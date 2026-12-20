from sqlalchemy.orm import Session

from app.CRUD_logic.artist_CRUD import ArtistCRUD
from app.CRUD_logic.release_CRUD import ReleaseCRUD
from app.CRUD_logic.track_CRUD import TrackCRUD
from app.businesslogic.errors import NotFoundError


class CatalogLogic:
    def __init__(self, session: Session):
        self.artists = ArtistCRUD(session)
        self.releases = ReleaseCRUD(session)
        self.tracks = TrackCRUD(session)

    def visible_artist(self, artist_id: int):
        artist = self.artists.get_by_id(artist_id)
        if artist is None or not artist.is_available:
            raise NotFoundError("Артист не найден или недоступен")
        return artist

    def visible_release(self, release_id: int):
        release = self.releases.get_by_id(release_id)
        if release is None or not release.is_available:
            raise NotFoundError("Релиз не найден или недоступен")
        self.visible_artist(release.artist_id)
        return release

    def visible_track(self, track_id: int):
        track = self.tracks.get_by_id(track_id)
        if track is None or not track.is_available:
            raise NotFoundError("Трек не найден или недоступен")
        self.visible_release(track.release_id)
        return track
