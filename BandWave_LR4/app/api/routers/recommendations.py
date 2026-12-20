import logging

import grpc
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.api.responses import RecommendationsResponse
from app.api.security import current_user, get_db
from app.businesslogic.recommendation_logic import RecommendationLogic
from app.recommendations.client import RecommendationClient, get_recommendation_client

logger = logging.getLogger("bandwave.api")
router = APIRouter()


@router.get("/recommendations", tags=["Рекомендации"], response_model=RecommendationsResponse)
def recommendations(
    request: Request,
    limit: int = Query(10, ge=1, le=50),
    user_id: int = Depends(current_user),
    db: Session = Depends(get_db),
    client: RecommendationClient = Depends(get_recommendation_client),
):
    request_id = request.state.request_id
    logger.info("[API] request_id=%s HTTP GET /recommendations user_id=%s", request_id, user_id)
    try:
        return RecommendationLogic(db, client).get_recommendations(user_id, limit, request_id)
    except grpc.RpcError as exc:
        code = exc.code()
        logger.warning("[API] request_id=%s gRPC error %s", request_id, code)
        if code == grpc.StatusCode.DEADLINE_EXCEEDED:
            raise HTTPException(status_code=504, detail="Сервис рекомендаций превысил время ожидания") from exc
        if code == grpc.StatusCode.UNAVAILABLE:
            raise HTTPException(status_code=503, detail="Сервис рекомендаций временно недоступен") from exc
        raise HTTPException(status_code=502, detail="Ошибка сервиса рекомендаций") from exc
