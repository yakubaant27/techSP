from app.api.responses import PlaylistResponse, TrackResponse
from fastapi import APIRouter
from fastapi import Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.api.schemas import PlaylistCreate, PlaylistUpdate
from app.api.security import get_db, current_user, optional_identity
from app.businesslogic.playlist_logic import PlaylistLogic
from app.models.playlist import Playlist

router = APIRouter()


@router.get("/playlists/mine", tags=["Плейлисты"], response_model=list[PlaylistResponse])
def my_playlists(user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(PlaylistLogic(db).get_user_playlists, user_id)


@router.get("/playlists", tags=["Плейлисты"], response_model=list[PlaylistResponse])
def public_playlists(limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    return db.scalars(select(Playlist).where(Playlist.is_public.is_(True)).limit(limit)).all()


@router.post("/playlists", status_code=201, tags=["Плейлисты"], response_model=PlaylistResponse)
def create_playlist(data: PlaylistCreate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(PlaylistLogic(db).create_playlist, user_id, **data.model_dump())


@router.get("/playlists/{playlist_id}", tags=["Плейлисты"], response_model=PlaylistResponse)
def get_playlist(playlist_id: int, identity=Depends(optional_identity), db: Session = Depends(get_db)):
    playlist = execute(PlaylistLogic(db).get_playlist, playlist_id)
    if not playlist.is_public and not (identity and (identity["role"] == "admin" or (identity["role"] == "user" and identity["id"] == playlist.user_id))):
        raise HTTPException(403, "Приватный плейлист")
    return playlist


@router.patch("/playlists/{playlist_id}", tags=["Плейлисты"], response_model=PlaylistResponse)
def update_playlist(playlist_id: int, data: PlaylistUpdate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(PlaylistLogic(db).update_playlist, user_id, playlist_id, **data.model_dump(exclude_unset=True))


@router.delete("/playlists/{playlist_id}", tags=["Плейлисты"])
def delete_playlist(playlist_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(PlaylistLogic(db).delete_playlist, user_id, playlist_id)


@router.get("/playlists/{playlist_id}/tracks", tags=["Плейлисты"], response_model=list[TrackResponse])
def playlist_tracks(playlist_id: int, identity=Depends(optional_identity), db: Session = Depends(get_db)):
    playlist = execute(PlaylistLogic(db).get_playlist, playlist_id)
    if not playlist.is_public and not (identity and (identity["role"] == "admin" or (identity["role"] == "user" and identity["id"] == playlist.user_id))):
        raise HTTPException(403, "Приватный плейлист")
    return execute(PlaylistLogic(db).get_tracks, playlist_id)


@router.post("/playlists/{playlist_id}/tracks/{track_id}", tags=["Плейлисты"])
def playlist_add_track(playlist_id: int, track_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(PlaylistLogic(db).add_track, user_id, playlist_id, track_id)


@router.delete("/playlists/{playlist_id}/tracks/{track_id}", tags=["Плейлисты"])
def playlist_remove_track(playlist_id: int, track_id: int, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(PlaylistLogic(db).remove_track, user_id, playlist_id, track_id)
