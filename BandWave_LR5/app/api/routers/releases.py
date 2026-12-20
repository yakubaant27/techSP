from app.api.responses import ReleaseResponse
from fastapi import APIRouter, BackgroundTasks
from fastapi import Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.businesslogic.catalog_logic import CatalogLogic
from app.api.schemas import ReleaseCreate, ReleaseUpdate
from app.api.security import get_db, current_user
from app.businesslogic.release_logic import ReleaseLogic
from app.models.artist import Artist
from app.models.release import Release
from app.notifications.publisher import publish_new_release

router = APIRouter()


@router.get("/releases", tags=["Каталог"], response_model=list[ReleaseResponse])
def releases(q: str | None = None, artist_id: int | None = None, limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    statement = select(Release).join(Artist).where(Release.is_available.is_(True), Artist.is_available.is_(True))
    if q:
        statement = statement.where(Release.title.ilike(f"%{q}%"))
    if artist_id is not None:
        statement = statement.where(Release.artist_id == artist_id)
    return db.scalars(statement.limit(limit)).all()


@router.post("/releases", status_code=201, tags=["Каталог"], response_model=ReleaseResponse)
def create_release(data: ReleaseCreate, background_tasks: BackgroundTasks,
                   user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    release = execute(ReleaseLogic(db).create_release, user_id, **data.model_dump())
    background_tasks.add_task(
        publish_new_release, release_id=release.id,
        artist_id=release.artist_id, title=release.title,
    )
    return release


@router.get("/releases/{release_id}", tags=["Каталог"], response_model=ReleaseResponse)
def get_release(release_id: int, db: Session = Depends(get_db)):
    return execute(CatalogLogic(db).visible_release, release_id)


@router.patch("/releases/{release_id}", tags=["Каталог"], response_model=ReleaseResponse)
def update_release(release_id: int, data: ReleaseUpdate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(ReleaseLogic(db).update_release, user_id, release_id, **data.model_dump(exclude_unset=True))


@router.delete("/releases/{release_id}", tags=["Каталог"], response_model=ReleaseResponse)
def delete_release(release_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(ReleaseLogic(db).deactivate_release, user_id, release_id)
