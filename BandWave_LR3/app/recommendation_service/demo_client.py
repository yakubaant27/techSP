import os
import grpc
from app.grpc_generated import recommendations_pb2 as pb
from app.grpc_generated import recommendations_pb2_grpc as rpc


def main():
    address = os.getenv("GRPC_TARGET", "127.0.0.1:50051")
    with grpc.insecure_channel(address) as channel:
        response = rpc.RecommendationServiceStub(channel).Recommend(
            pb.RecommendationRequest(
                user_id=1, request_id="grpc-demo", limit=3,
                preferences=[pb.GenreAffinity(genre_id=1, genre_name="Rock", weight=5)],
                candidates=[
                    pb.CandidateTrack(track_id=101, genre_ids=[1], play_count=2, like_count=1),
                    pb.CandidateTrack(track_id=102, genre_ids=[2], play_count=30, like_count=5),
                    pb.CandidateTrack(track_id=103, genre_ids=[1, 2], play_count=10),
                ],
            ), timeout=3,
        )
    for item in response.tracks:
        print(f"track_id={item.track_id} score={item.score:.2f} reason={item.reason}")


if __name__ == "__main__":
    main()
