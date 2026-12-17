from collections import Counter
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.grpc_generated import recommendations_pb2 as pb
from app.models.artist import Artist
from app.models.genre import Genre
from app.models.like import Like
from app.models.playlist import Playlist
from app.models.playlist_track import PlaylistTrack
from app.models.release import Release
from app.models.track import Track
from app.models.track_genre import TrackGenre
from app.models.track_listen_history import TrackListenHistory
from app.models.user_release_library import UserReleaseLibrary

MAX_SIGNALS = 100
MAX_CANDIDATES = 1500


@dataclass
class RecommendationInput:
    preferences: list[pb.GenreAffinity]
    candidates: list[pb.CandidateTrack]
    excluded_track_ids: list[int]


class RecommendationCollector:
    def __init__(self, session: Session):
        self.session = session

    def build(self, user_id: int) -> RecommendationInput:
        db = self.session
        listens = list(db.scalars(
            select(TrackListenHistory.track_id).where(TrackListenHistory.user_id == user_id)
            .order_by(TrackListenHistory.listened_at.desc(), TrackListenHistory.id.desc())
            .limit(MAX_SIGNALS)
        ))
        liked = list(db.scalars(select(Like.track_id).where(Like.user_id == user_id).limit(MAX_SIGNALS)))
        playlist_tracks = list(db.scalars(
            select(PlaylistTrack.track_id).join(Playlist, Playlist.id == PlaylistTrack.playlist_id)
            .where(Playlist.user_id == user_id).limit(MAX_SIGNALS)
        ))
        library_tracks = list(db.scalars(
            select(Track.id).join(UserReleaseLibrary, UserReleaseLibrary.release_id == Track.release_id)
            .where(UserReleaseLibrary.user_id == user_id).limit(MAX_SIGNALS)
        ))
        signals = Counter(listens)
        signals.update({track_id: 3 for track_id in set(liked)})
        signals.update({track_id: 2 for track_id in set(playlist_tracks)})
        signals.update({track_id: 1 for track_id in set(library_tracks)})
        excluded = sorted(set(listens) | set(liked) | set(playlist_tracks))

        genre_affinity = Counter()
        if signals:
            stmt = select(TrackGenre.track_id, TrackGenre.genre_id).where(TrackGenre.track_id.in_(signals))
            for track_id, genre_id in db.execute(stmt):
                genre_affinity[genre_id] += signals[track_id]
        preferences = []
        if genre_affinity:
            names = dict(db.execute(select(Genre.id, Genre.name).where(Genre.id.in_(genre_affinity))).all())
            preferences = [
                pb.GenreAffinity(genre_id=genre_id, genre_name=names.get(genre_id, ""), weight=float(weight))
                for genre_id, weight in sorted(genre_affinity.items())
            ]

        listens_total = (select(TrackListenHistory.track_id.label("track_id"), func.count().label("n"))
                         .group_by(TrackListenHistory.track_id).subquery())
        likes_total = (select(Like.track_id.label("track_id"), func.count().label("n"))
                       .group_by(Like.track_id).subquery())
        plays = func.coalesce(listens_total.c.n, 0)
        likes = func.coalesce(likes_total.c.n, 0)
        stmt = (
            select(Track.id, plays, likes)
            .join(Release, Release.id == Track.release_id)
            .join(Artist, Artist.id == Release.artist_id)
            .outerjoin(listens_total, listens_total.c.track_id == Track.id)
            .outerjoin(likes_total, likes_total.c.track_id == Track.id)
            .where(Track.is_available.is_(True), Release.is_available.is_(True), Artist.is_available.is_(True))
            .order_by(plays.desc(), Track.id).limit(MAX_CANDIDATES)
        )
        if excluded:
            stmt = stmt.where(Track.id.not_in(excluded))
        rows = list(db.execute(stmt))
        candidates_by_id = {
            track_id: pb.CandidateTrack(track_id=track_id, play_count=int(play_count), like_count=int(like_count))
            for track_id, play_count, like_count in rows
        }
        if candidates_by_id:
            for track_id, genre_id in db.execute(
                select(TrackGenre.track_id, TrackGenre.genre_id).where(TrackGenre.track_id.in_(candidates_by_id))
            ):
                candidates_by_id[track_id].genre_ids.append(genre_id)

        return RecommendationInput(preferences, list(candidates_by_id.values()), excluded)
