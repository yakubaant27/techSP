import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.api.database import get_session_factory
from app.models.admin import Admin
from app.models.user import User

bearer = HTTPBearer(auto_error=False)


def  get_db():
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()


def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm, salt, expected = stored.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200_000)
        return hmac.compare_digest(digest, bytes.fromhex(expected))
    except (ValueError, TypeError):
        return False


def create_token(person_id: int, role: str) -> str:
    secret = os.getenv("JWT_SECRET_KEY")
    if not secret or len(secret) < 32:
        raise HTTPException(500, "JWT_SECRET_KEY должен содержать не менее 32 символов")
    expires = datetime.now(timezone.utc) + timedelta(minutes=int(os.getenv("JWT_EXPIRE_MINUTES", "60")))
    return jwt.encode({"sub": str(person_id), "role": role, "exp": expires}, secret, algorithm="HS256")


def current_identity(credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                     db: Session = Depends(get_db)):
    if credentials is None:
        raise HTTPException(401, "Необходим Bearer-токен", headers={"WWW-Authenticate": "Bearer"})
    try:
        data = jwt.decode(credentials.credentials, os.getenv("JWT_SECRET_KEY", ""), algorithms=["HS256"])
        person_id = int(data["sub"])
        role = data["role"]
        if role not in ("user", "admin"):
            raise ValueError("Некорректная роль")
    except (jwt.PyJWTError, KeyError, ValueError, TypeError):
        raise HTTPException(401, "Недействительный или просроченный токен")
    person = db.get(User if role == "user" else Admin, person_id)
    if person is None or (role == "user" and not person.is_active):
        raise HTTPException(401, "Аккаунт недоступен")
    return {"id": person_id, "role": role, "person": person}


def optional_identity(credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                      db: Session = Depends(get_db)):
    if credentials is None:
        return None
    return current_identity(credentials, db)


def current_user(identity=Depends(current_identity)):
    if identity["role"] != "user":
        raise HTTPException(403, "Доступно только пользователю")
    return identity["id"]


def current_admin(identity=Depends(current_identity)):
    if identity["role"] != "admin":
        raise HTTPException(403, "Доступно только администратору")
    return identity["id"]
