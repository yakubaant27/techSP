from app.api.responses import PlaylistResponse, ReleaseResponse
from fastapi import APIRouter
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.businesslogic.catalog_logic import CatalogLogic
from app.api.security import get_db, current_user
from app.businesslogic.library_logic import LibraryLogic
from app.models.playlist import Playlist

router = APIRouter()


@router.get("/library/playlists", tags=["Библиотека"], response_model=list[PlaylistResponse])
def library_playlists(user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(LibraryLogic(db).get_playlists, user_id)


@router.post("/library/playlists/{playlist_id}", tags=["Библиотека"])
def library_add_playlist(playlist_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    playlist = db.get(Playlist, playlist_id)
    if playlist is None or (not playlist.is_public and playlist.user_id != user_id):
        raise HTTPException(403, "Плейлист недоступен")
    return execute(LibraryLogic(db).add_playlist, user_id, playlist_id)


@router.delete("/library/playlists/{playlist_id}", tags=["Библиотека"])
def library_remove_playlist(playlist_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(LibraryLogic(db).remove_playlist, user_id, playlist_id)


@router.get("/library/releases", tags=["Библиотека"], response_model=list[ReleaseResponse])
def library_releases(user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(LibraryLogic(db).get_releases, user_id)


@router.post("/library/releases/{release_id}", tags=["Библиотека"])
def library_add_release(release_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    execute(CatalogLogic(db).visible_release, release_id)
    return execute(LibraryLogic(db).add_release, user_id, release_id)


@router.delete("/library/releases/{release_id}", tags=["Библиотека"])
def library_remove_release(release_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(LibraryLogic(db).remove_release, user_id, release_id)
