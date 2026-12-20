import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.responses import RecommendedTrackResponse, RecommendationsResponse
from app.grpc_generated import recommendations_pb2 as pb
from app.models.artist import Artist
from app.models.release import Release
from app.models.track import Track
from app.recommendations.collector import RecommendationCollector

logger = logging.getLogger("bandwave.api.recommendations")


class RecommendationLogic:
    def __init__(self, session: Session, rpc_client):
        self.session = session
        self.rpc_client = rpc_client

    def get_recommendations(self, user_id: int, limit: int, request_id: str) -> RecommendationsResponse:
        data = RecommendationCollector(self.session).build(user_id)
        request = pb.RecommendationRequest(
            user_id=user_id, preferences=data.preferences, candidates=data.candidates,
            excluded_track_ids=data.excluded_track_ids, limit=limit, request_id=request_id,
        )
        result = self.rpc_client.recommend(request)
        logger.info("[API <- gRPC] request_id=%s received=%s", request_id, len(result.tracks))

        ids = [item.track_id for item in result.tracks]
        metadata = {}
        if ids:
            stmt = (select(Track, Release, Artist).join(Release, Track.release_id == Release.id)
                    .join(Artist, Release.artist_id == Artist.id)
                    .where(Track.id.in_(ids), Track.is_available.is_(True),
                           Release.is_available.is_(True), Artist.is_available.is_(True)))
            metadata = {track.id: (track, release, artist) for track, release, artist in self.session.execute(stmt)}
        items = []
        for item in result.tracks:
            if item.track_id not in metadata:
                continue
            track, release, artist = metadata[item.track_id]
            items.append(RecommendedTrackResponse(track=track, artist_name=artist.artist_name,
                                                   release_title=release.title, score=item.score,
                                                   reason=item.reason))
        return RecommendationsResponse(user_id=user_id, request_id=request_id, items=items)
