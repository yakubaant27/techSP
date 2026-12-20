from app.api.responses import TrackResponse
from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.api.security import get_db, current_user
from app.businesslogic.like_logic import LikeLogic

router = APIRouter()


@router.post("/likes/tracks/{track_id}", tags=["Лайки"])
def like(track_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(LikeLogic(db).like_track, user_id, track_id)


@router.delete("/likes/tracks/{track_id}", tags=["Лайки"])
def unlike(track_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(LikeLogic(db).unlike_track, user_id, track_id)


@router.get("/likes/tracks", tags=["Лайки"], response_model=list[TrackResponse])
def liked_tracks(user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(LikeLogic(db).get_liked_tracks, user_id)
