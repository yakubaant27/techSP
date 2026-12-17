import atexit
import logging
import os
from pathlib import Path
from dotenv import load_dotenv
from functools import lru_cache

import grpc

from app.grpc_generated import recommendations_pb2 as pb
from app.grpc_generated import recommendations_pb2_grpc as rpc

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

logger = logging.getLogger("bandwave.api.grpc")


class RecommendationClient:
    def __init__(self, address: str):
        self.channel = grpc.insecure_channel(address)
        self.stub = rpc.RecommendationServiceStub(self.channel)
        self.address = address

    def recommend(self, request: pb.RecommendationRequest) -> pb.RecommendationResponse:
        timeout = float(os.getenv("GRPC_TIMEOUT_SECONDS", "3"))
        logger.info("[API -> gRPC] request_id=%s target=%s candidates=%s", request.request_id,
                    self.address, len(request.candidates))
        return self.stub.Recommend(request, timeout=timeout)

    def close(self):
        self.channel.close()


@lru_cache(maxsize=1)
def get_recommendation_client() -> RecommendationClient:
    client = RecommendationClient(os.getenv("GRPC_TARGET", "127.0.0.1:50051"))
    atexit.register(client.close)
    return client
