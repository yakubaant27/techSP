from app.api.responses import ListenHistoryResponse
from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.businesslogic.catalog_logic import CatalogLogic
from app.api.schemas import ListenCreate
from app.api.security import get_db, current_user
from app.businesslogic.listen_history_logic import ListenHistoryLogic

router = APIRouter()


@router.post("/tracks/{track_id}/listens", tags=["Прослушивания"])
def listen(track_id: int, data: ListenCreate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    execute(CatalogLogic(db).visible_track, track_id)
    return execute(ListenHistoryLogic(db).record_listen, track_id, data.listened_seconds, user_id)


@router.get("/listens/mine", tags=["Прослушивания"], response_model=list[ListenHistoryResponse])
def history(user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(ListenHistoryLogic(db).get_user_history, user_id)


@router.get("/tracks/{track_id}/listens/count", tags=["Прослушивания"])
def listen_count(track_id: int, db: Session = Depends(get_db)):
    execute(CatalogLogic(db).visible_track, track_id)
    return {"count": execute(ListenHistoryLogic(db).get_track_listen_count, track_id)}
