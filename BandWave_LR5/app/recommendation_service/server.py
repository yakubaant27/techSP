import logging
import os
from pathlib import Path
from dotenv import load_dotenv
from concurrent import futures

import grpc

from app.grpc_generated import recommendations_pb2_grpc as rpc
from app.recommendation_service.algorithm import recommend

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

logger = logging.getLogger("bandwave.grpc")


class RecommendationServicer(rpc.RecommendationServiceServicer):
    def Recommend(self, request, context):
        request_id = request.request_id or "неизвестен"

        logger.info(
            "[gRPC] Получен запрос: ID запроса=%s, ID пользователя=%s, "
            "количество треков-кандидатов=%s, количество предпочитаемых жанров=%s",
            request_id,
            request.user_id,
            len(request.candidates),
            len(request.preferences)
        )

        if request.user_id < 1 or not 1 <= request.limit <= 50 or len(request.candidates) > 2000:
            context.abort(
                grpc.StatusCode.INVALID_ARGUMENT,
                "Некорректный запрос рекомендаций"
            )

        result = recommend(request)

        logger.info(
            "[gRPC] Запрос ID=%s обработан. Количество рекомендованных треков=%s",
            request_id,
            len(result.tracks)
        )

        return result

def create_server(bind_address: str | None = None):

    server = grpc.server(futures.ThreadPoolExecutor(max_workers=8))

    rpc.add_RecommendationServiceServicer_to_server(
        RecommendationServicer(),
        server
    )
    address = bind_address or os.getenv("GRPC_BIND", "127.0.0.1:50051")

    port = server.add_insecure_port(address)

    if port == 0:
        raise RuntimeError(
            f"Не удалось запустить gRPC-сервер по адресу {address}"
        )

    return server, port


def main():
    server, port = create_server()
    server.start()

    logger.info(
        "[gRPC] Сервер рекомендаций успешно запущен на порту %s",
        port
    )

    try:
        server.wait_for_termination()

    except KeyboardInterrupt:
        logger.info("[gRPC] Остановка сервера...")
        server.stop(grace=3).wait()


if __name__ == "__main__":
    main()
