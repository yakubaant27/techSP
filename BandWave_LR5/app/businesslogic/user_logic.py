from app.businesslogic.errors import NotFoundError
import hashlib
import os

from sqlalchemy.orm import Session

from app.CRUD_logic.playlist_CRUD import PlaylistCRUD
from app.CRUD_logic.user_CRUD import UserCRUD
from app.models.playlist import Playlist
from app.models.user import User

class UserLogic:
    def __init__(self, session: Session):
        self.session = session
        self.user_crud = UserCRUD(session)
        self.playlist_crud = PlaylistCRUD(session)

    @staticmethod
    def _hash_password(password: str) -> str:
        if len(password) < 6:
            raise ValueError("Пароль должен содержать не менее 6 символов")

        salt = os.urandom(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
        return f"pbkdf2_sha256${salt.hex()}${digest.hex()}"

    def register(self, username: str, email: str, password: str, nickname: str, avatar_url: str | None = None, description: str | None = None) -> User:
        if self.user_crud.get_by_username(username) is not None:
            raise ValueError("Пользователь с таким username уже существует")

        if self.user_crud.get_by_email(email) is not None:
            raise ValueError("Пользователь с таким email уже существует")

        try:
            user = User(username=username, email=email, password_hash=self._hash_password(password), nickname=nickname, avatar_url=avatar_url, description=description)
            self.user_crud.create(user)

            favorites = Playlist(user_id=user.id, name="Favorites", description="Любимые треки", is_public=False, is_favorites=True)
            self.playlist_crud.create(favorites)

            self.session.commit()
            self.session.refresh(user)

            return user

        except Exception:
            self.session.rollback()
            raise

    def get_profile(self, user_id: int) -> User:
        user = self.user_crud.get_by_id(user_id)
        if user is None:
            raise NotFoundError("Пользователь не найден")

        if not user.is_active:
            raise ValueError("Пользователь деактивирован")

        return user

    def update_profile(self, user_id: int, **fields) -> User:
        user = self.get_profile(user_id)

        if "username" in fields:
            existing = self.user_crud.get_by_username(fields["username"])

            if existing is not None and existing.id != user.id:
                raise ValueError("Пользователь с таким username уже существует")

        if "email" in fields:
            existing = self.user_crud.get_by_email(fields["email"])

            if existing is not None and existing.id != user.id:
                raise ValueError("Пользователь с таким email уже существует")

        if "password" in fields:
            fields["password_hash"] = self._hash_password(fields.pop("password"))

        try:
            user = self.user_crud.update(user, **fields)
            self.session.commit()
            self.session.refresh(user)

            return user

        except Exception:
            self.session.rollback()
            raise

    def deactivate(self, user_id: int) -> User:
        user = self.get_profile(user_id)

        try:
            user = self.user_crud.deactivate(user)
            self.session.commit()
            return user

        except Exception:
            self.session.rollback()
            raise
