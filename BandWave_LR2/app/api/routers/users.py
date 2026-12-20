from app.api.responses import UserResponse
from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.api.schemas import ProfileUpdate
from app.api.security import get_db, current_user
from app.businesslogic.user_logic import UserLogic

router = APIRouter()


@router.get("/users/me", tags=["Пользователи"], response_model=UserResponse)
def profile(user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(UserLogic(db).get_profile, user_id)


@router.patch("/users/me", tags=["Пользователи"], response_model=UserResponse)
def update_profile(data: ProfileUpdate, user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(UserLogic(db).update_profile, user_id, **data.model_dump(exclude_unset=True))


@router.delete("/users/me", tags=["Пользователи"], response_model=UserResponse)
def deactivate_profile(user_id: int = Depends(current_user), db: Session = Depends(get_db)):
    return execute(UserLogic(db).deactivate, user_id)
