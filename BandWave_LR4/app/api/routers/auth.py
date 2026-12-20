from app.api.responses import TokenResponse, UserResponse
from fastapi import APIRouter
from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.api.schemas import Register, Login
from app.api.security import get_db, verify_password, create_token
from app.businesslogic.user_logic import UserLogic
from app.models.user import User
from app.models.admin import Admin

router = APIRouter()


@router.post("/auth/register", status_code=201, tags=["Авторизация"], response_model=UserResponse)
def register(data: Register, db: Session = Depends(get_db)):
    return execute(UserLogic(db).register, **data.model_dump())


@router.post("/auth/login", tags=["Авторизация"], response_model=TokenResponse)
def login(data: Login, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where((User.username == data.login) | (User.email == data.login)))
    if user is None or not user.is_active or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Неверный логин или пароль")
    return {"access_token": create_token(user.id, "user"), "token_type": "bearer"}


@router.post("/auth/admin/login", tags=["Авторизация"], response_model=TokenResponse)
def admin_login(data: Login, db: Session = Depends(get_db)):
    admin = db.scalar(select(Admin).where(Admin.email == data.login))
    if admin is None or not verify_password(data.password, admin.password_hash):
        raise HTTPException(401, "Неверный логин или пароль")
    return {"access_token": create_token(admin.id, "admin"), "token_type": "bearer"}
