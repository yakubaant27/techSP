from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.playlist import Playlist
from app.models.release import Release
from app.models.user_playlist_library import UserPlaylistLibrary
from app.models.user_release_library import UserReleaseLibrary

class PlaylistLibraryCRUD:
    def __init__(self, session: Session):
        self.session = session

    def add(self, user_id: int, playlist_id: int) -> UserPlaylistLibrary:
        item = UserPlaylistLibrary(user_id=user_id, playlist_id=playlist_id)
        self.session.add(item)
        self.session.flush()

        return item

    def exists(self, user_id: int, playlist_id: int) -> bool:
        return self.session.get(UserPlaylistLibrary, (user_id, playlist_id)) is not None

    def remove(self, user_id: int, playlist_id: int) -> None:
        item = self.session.get(UserPlaylistLibrary, (user_id, playlist_id))

        if item is not None:
            self.session.delete(item)
            self.session.flush()

    def get_user_playlists(self, user_id: int) -> list[Playlist]:
        stmt = (select(Playlist).join(UserPlaylistLibrary, UserPlaylistLibrary.playlist_id == Playlist.id)
            .where(UserPlaylistLibrary.user_id == user_id).order_by(UserPlaylistLibrary.added_at.desc()))

        return list(self.session.scalars(stmt).all())

class ReleaseLibraryCRUD:
    def __init__(self, session: Session):
        self.session = session

    def add(self, user_id: int, release_id: int) -> UserReleaseLibrary:
        item = UserReleaseLibrary(user_id=user_id, release_id=release_id)
        self.session.add(item)
        self.session.flush()

        return item

    def exists(self, user_id: int, release_id: int) -> bool:
        return self.session.get(UserReleaseLibrary, (user_id, release_id)) is not None

    def remove(self, user_id: int, release_id: int) -> None:
        item = self.session.get(UserReleaseLibrary, (user_id, release_id))

        if item is not None:
            self.session.delete(item)
            self.session.flush()

    def get_user_releases(self, user_id: int) -> list[Release]:
        stmt = (select(Release).join(UserReleaseLibrary, UserReleaseLibrary.release_id == Release.id)
            .where(UserReleaseLibrary.user_id == user_id).order_by(UserReleaseLibrary.added_at.desc()))

        return list(self.session.scalars(stmt).all())
