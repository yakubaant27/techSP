from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.businesslogic.catalog_logic import CatalogLogic
from app.api.security import get_db, current_user
from app.businesslogic.subscription_logic import SubscriptionLogic

router = APIRouter()


@router.post("/subscriptions/{artist_id}", tags=["Подписки"])
def subscribe(artist_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(SubscriptionLogic(db).subscribe, user_id, artist_id)


@router.delete("/subscriptions/{artist_id}", tags=["Подписки"])
def unsubscribe(artist_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(SubscriptionLogic(db).unsubscribe, user_id, artist_id)


@router.get("/subscriptions", tags=["Подписки"])
def subscriptions(user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(SubscriptionLogic(db).get_user_subscriptions, user_id)


@router.get("/artists/{artist_id}/subscribers/count", tags=["Подписки"])
def subscribers_count(artist_id: int, db: Session = Depends(get_db)):
    execute(CatalogLogic(db).visible_artist, artist_id)
    return {"count": execute(SubscriptionLogic(db).count_artist_subscribers, artist_id)}
