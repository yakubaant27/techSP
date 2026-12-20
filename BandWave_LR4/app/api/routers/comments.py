from app.api.responses import ReleaseCommentResponse, TrackCommentResponse
from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.businesslogic.catalog_logic import CatalogLogic
from app.api.schemas import CommentCreate
from app.api.security import get_db, current_user
from app.businesslogic.comment_logic import CommentLogic

router = APIRouter()


@router.get("/tracks/{item_id}/comments", tags=["Комментарии"], response_model=list[TrackCommentResponse])
def track_comments(item_id: int, db: Session = Depends(get_db)):
    execute(CatalogLogic(db).visible_track, item_id)
    return execute(CommentLogic(db).get_track_comments, item_id)


@router.post("/tracks/{item_id}/comments", status_code=201, tags=["Комментарии"], response_model=TrackCommentResponse)
def create_track_comment(item_id: int, data: CommentCreate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    execute(CatalogLogic(db).visible_track, item_id)
    return execute(CommentLogic(db).create_track_comment, user_id, item_id, data.text)


@router.post("/comments/track/{comment_id}/replies", status_code=201, tags=["Комментарии"], response_model=TrackCommentResponse)
def reply_track_comment(comment_id: int, data: CommentCreate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(CommentLogic(db).reply_to_track_comment, user_id, comment_id, data.text)


@router.patch("/comments/track/{comment_id}", tags=["Комментарии"], response_model=TrackCommentResponse)
def update_track_comment(comment_id: int, data: CommentCreate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(CommentLogic(db).update_track_comment, user_id, comment_id, data.text)


@router.delete("/comments/track/{comment_id}", tags=["Комментарии"])
def delete_track_comment(comment_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(CommentLogic(db).delete_track_comment, user_id, comment_id)


@router.post("/comments/track/{comment_id}/likes", tags=["Комментарии"])
def like_track_comment(comment_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(CommentLogic(db).like_track_comment, user_id, comment_id)


@router.delete("/comments/track/{comment_id}/likes", tags=["Комментарии"])
def unlike_track_comment(comment_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(CommentLogic(db).unlike_track_comment, user_id, comment_id)


@router.get("/releases/{item_id}/comments", tags=["Комментарии"], response_model=list[ReleaseCommentResponse])
def release_comments(item_id: int, db: Session = Depends(get_db)):
    execute(CatalogLogic(db).visible_release, item_id)
    return execute(CommentLogic(db).get_release_comments, item_id)


@router.post("/releases/{item_id}/comments", status_code=201, tags=["Комментарии"], response_model=ReleaseCommentResponse)
def create_release_comment(item_id: int, data: CommentCreate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    execute(CatalogLogic(db).visible_release, item_id)
    return execute(CommentLogic(db).create_release_comment, user_id, item_id, data.text)


@router.post("/comments/release/{comment_id}/replies", status_code=201, tags=["Комментарии"], response_model=ReleaseCommentResponse)
def reply_release_comment(comment_id: int, data: CommentCreate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(CommentLogic(db).reply_to_release_comment, user_id, comment_id, data.text)


@router.patch("/comments/release/{comment_id}", tags=["Комментарии"], response_model=ReleaseCommentResponse)
def update_release_comment(comment_id: int, data: CommentCreate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(CommentLogic(db).update_release_comment, user_id, comment_id, data.text)


@router.delete("/comments/release/{comment_id}", tags=["Комментарии"])
def delete_release_comment(comment_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(CommentLogic(db).delete_release_comment, user_id, comment_id)


@router.post("/comments/release/{comment_id}/likes", tags=["Комментарии"])
def like_release_comment(comment_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(CommentLogic(db).like_release_comment, user_id, comment_id)


@router.delete("/comments/release/{comment_id}/likes", tags=["Комментарии"])
def unlike_release_comment(comment_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(CommentLogic(db).unlike_release_comment, user_id, comment_id)
