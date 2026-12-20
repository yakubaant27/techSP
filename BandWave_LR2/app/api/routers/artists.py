from app.api.responses import ArtistResponse
from fastapi import APIRouter
from fastapi import Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.businesslogic.catalog_logic import CatalogLogic
from app.api.schemas import ArtistCreate, ArtistUpdate
from app.api.security import get_db, current_user
from app.businesslogic.artist_logic import ArtistLogic
from app.models.artist import Artist

router = APIRouter()


@router.get("/artists", tags=["Каталог"], response_model=list[ArtistResponse])
def artists(q: str | None = None, limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    statement = select(Artist).where(Artist.is_available.is_(True))
    if q:
        statement = statement.where(Artist.artist_name.ilike(f"%{q}%"))
    return db.scalars(statement.limit(limit)).all()


@router.post("/artists", status_code=201, tags=["Каталог"], response_model=ArtistResponse)
def create_artist(data: ArtistCreate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(ArtistLogic(db).create_artist, user_id, **data.model_dump())


@router.get("/artists/mine", tags=["Каталог"], response_model=list[ArtistResponse])
def my_artists(user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(ArtistLogic(db).get_user_artists, user_id)


@router.get("/artists/{artist_id}", tags=["Каталог"], response_model=ArtistResponse)
def get_artist(artist_id: int, db: Session = Depends(get_db)):
    return execute(CatalogLogic(db).visible_artist, artist_id)


@router.patch("/artists/{artist_id}", tags=["Каталог"], response_model=ArtistResponse)
def update_artist(artist_id: int, data: ArtistUpdate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(ArtistLogic(db).update_artist, user_id, artist_id, **data.model_dump(exclude_unset=True))


@router.delete("/artists/{artist_id}", tags=["Каталог"], response_model=ArtistResponse)
def delete_artist(artist_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(ArtistLogic(db).deactivate_artist, user_id, artist_id)
