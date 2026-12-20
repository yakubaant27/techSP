import math

from app.grpc_generated import recommendations_pb2 as pb


def recommend(request: pb.RecommendationRequest) -> pb.RecommendationResponse:
    affinity = {item.genre_id: max(0.0, item.weight) for item in request.preferences}
    genre_names = {item.genre_id: item.genre_name for item in request.preferences}
    total_weight = sum(affinity.values()) or 1.0
    excluded = set(request.excluded_track_ids)
    ranking = []

    for candidate in request.candidates:
        if candidate.track_id in excluded:
            continue
        matching = [genre for genre in candidate.genre_ids if affinity.get(genre, 0.0) > 0]
        genre_score = 100.0 * sum(affinity[g] for g in set(matching)) / total_weight
        popularity_score = 3 * math.log1p(max(0, candidate.play_count))
        popularity_score += 2 * math.log1p(max(0, candidate.like_count))
        score = round(genre_score + popularity_score, 4)
        if matching:
            best_genre = max(matching, key=lambda g: (affinity[g], -g))
            reason = f"Совпадает любимый жанр: {genre_names.get(best_genre) or best_genre}"
        elif candidate.play_count or candidate.like_count:
            reason = "Популярная композиция"
        else:
            reason = "Новая композиция"
        ranking.append((score, candidate.track_id, reason))

    ranking.sort(key=lambda item: (-item[0], item[1]))
    result = pb.RecommendationResponse()
    for score, track_id, reason in ranking[:request.limit]:
        result.tracks.add(track_id=track_id, score=score, reason=reason)
    return result
