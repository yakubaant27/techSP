from app.api.responses import ArtistResponse, ReleaseResponse, TrackResponse
from fastapi import APIRouter
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.businesslogic.moderation_logic import ModerationLogic
from app.api.error_handling import execute
from app.api.security import get_db, current_admin

router = APIRouter()


@router.patch("/moderation/tracks/{track_id}/hide", tags=["Модерация"], response_model=TrackResponse)
def hide_track(track_id: int, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    return execute(ModerationLogic(db).hide_track, track_id)


@router.patch("/moderation/releases/{release_id}/hide", tags=["Модерация"], response_model=ReleaseResponse)
def hide_release(release_id: int, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    return execute(ModerationLogic(db).hide_release, release_id)


@router.patch("/moderation/artists/{artist_id}/hide", tags=["Модерация"], response_model=ArtistResponse)
def hide_artist(artist_id: int, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    return execute(ModerationLogic(db).hide_artist, artist_id)


@router.delete("/moderation/comments/track/{comment_id}", tags=["Модерация"])
def moderate_track_comment(comment_id: int, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    from app.models.track_comment import TrackComment
    comment = db.get(TrackComment, comment_id)
    if comment is None:
        raise HTTPException(404, "Комментарий не найден")
    db.delete(comment)
    db.commit()
    return {"deleted": True}


@router.delete("/moderation/comments/release/{comment_id}", tags=["Модерация"])
def moderate_release_comment(comment_id: int, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    from app.models.release_comment import ReleaseComment
    comment = db.get(ReleaseComment, comment_id)
    if comment is None:
        raise HTTPException(404, "Комментарий не найден")
    db.delete(comment)
    db.commit()
    return {"deleted": True}
