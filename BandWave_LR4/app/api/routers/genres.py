from app.api.responses import GenreResponse
from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.api.schemas import GenreCreate, GenreUpdate
from app.api.security import get_db, current_admin
from app.businesslogic.genre_logic import GenreLogic

router = APIRouter()


@router.get("/genres", tags=["Жанры"], response_model=list[GenreResponse])
def genres(db: Session = Depends(get_db)):
    return execute(GenreLogic(db).get_all_genres)


@router.get("/genres/{genre_id}", tags=["Жанры"], response_model=GenreResponse)
def get_genre(genre_id: int, db: Session = Depends(get_db)):
    return execute(GenreLogic(db).get_genre, genre_id)


@router.post("/genres", status_code=201, tags=["Жанры"], response_model=GenreResponse)
def create_genre(data: GenreCreate, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    return execute(GenreLogic(db).create_genre, **data.model_dump())


@router.patch("/genres/{genre_id}", tags=["Жанры"], response_model=GenreResponse)
def update_genre(genre_id: int, data: GenreUpdate, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    return execute(GenreLogic(db).update_genre, genre_id, **data.model_dump(exclude_unset=True))


@router.delete("/genres/{genre_id}", tags=["Жанры"])
def delete_genre(genre_id: int, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    return execute(GenreLogic(db).delete_genre, genre_id)
