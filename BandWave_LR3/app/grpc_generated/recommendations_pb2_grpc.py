import grpc
from app.grpc_generated import recommendations_pb2 as recommendations__pb2


class RecommendationServiceStub:
    def __init__(self, channel):
        self.Recommend = channel.unary_unary(
            "/bandwave.recommendations.v1.RecommendationService/Recommend",
            request_serializer=recommendations__pb2.RecommendationRequest.SerializeToString,
            response_deserializer=recommendations__pb2.RecommendationResponse.FromString,
        )


class RecommendationServiceServicer:
    def Recommend(self, request, context):
        context.abort(grpc.StatusCode.UNIMPLEMENTED, "Method not implemented")


def add_RecommendationServiceServicer_to_server(servicer, server):
    handlers = {
        "Recommend": grpc.unary_unary_rpc_method_handler(
            servicer.Recommend,
            request_deserializer=recommendations__pb2.RecommendationRequest.FromString,
            response_serializer=recommendations__pb2.RecommendationResponse.SerializeToString,
        )
    }
    server.add_generic_rpc_handlers((grpc.method_handlers_generic_handler(
        "bandwave.recommendations.v1.RecommendationService", handlers),))
