from app.api.responses import GenreResponse, TrackResponse
from fastapi import APIRouter
from fastapi import Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.businesslogic.catalog_logic import CatalogLogic
from app.api.schemas import TrackCreate, TrackUpdate
from app.api.security import get_db, current_user
from app.businesslogic.track_logic import TrackLogic
from app.models.artist import Artist
from app.models.release import Release
from app.models.track import Track

router = APIRouter()


@router.get("/tracks", tags=["Каталог"], response_model=list[TrackResponse])
def tracks(q: str | None = None, release_id: int | None = None, limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    statement = select(Track).join(Release).join(Artist).where(Track.is_available.is_(True), Release.is_available.is_(True), Artist.is_available.is_(True))
    if q:
        statement = statement.where(Track.title.ilike(f"%{q}%"))
    if release_id is not None:
        statement = statement.where(Track.release_id == release_id)
    return db.scalars(statement.limit(limit)).all()


@router.post("/tracks", status_code=201, tags=["Каталог"], response_model=TrackResponse)
def create_track(data: TrackCreate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(TrackLogic(db).create_track, user_id, **data.model_dump())


@router.get("/tracks/{track_id}", tags=["Каталог"], response_model=TrackResponse)
def get_track(track_id: int, db: Session = Depends(get_db)):
    return execute(CatalogLogic(db).visible_track, track_id)


@router.patch("/tracks/{track_id}", tags=["Каталог"], response_model=TrackResponse)
def update_track(track_id: int, data: TrackUpdate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(TrackLogic(db).update_track, user_id, track_id, **data.model_dump(exclude_unset=True))


@router.delete("/tracks/{track_id}", tags=["Каталог"], response_model=TrackResponse)
def delete_track(track_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(TrackLogic(db).deactivate_track, user_id, track_id)


@router.post("/tracks/{track_id}/genres/{genre_id}", tags=["Каталог"])
def add_track_genre(track_id: int, genre_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(TrackLogic(db).add_genre, user_id, track_id, genre_id)


@router.delete("/tracks/{track_id}/genres/{genre_id}", tags=["Каталог"])
def remove_track_genre(track_id: int, genre_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(TrackLogic(db).remove_genre, user_id, track_id, genre_id)


@router.get("/tracks/{track_id}/genres", tags=["Каталог"], response_model=list[GenreResponse])
def track_genres(track_id: int, db: Session = Depends(get_db)):
    execute(CatalogLogic(db).visible_track, track_id)
    return execute(TrackLogic(db).get_genres, track_id)
