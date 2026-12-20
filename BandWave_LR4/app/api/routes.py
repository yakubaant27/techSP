from fastapi import APIRouter
from app.api.routers import (
    auth, users, artists, releases, tracks, genres, playlists, likes,
    subscriptions, library, listens, admins, moderation, comments, recommendations)

router = APIRouter()
for module in (
    auth, users, artists, releases, tracks, genres, playlists, likes,
    subscriptions, library, listens, admins, moderation, comments, recommendations):
    router.include_router(module.router)
