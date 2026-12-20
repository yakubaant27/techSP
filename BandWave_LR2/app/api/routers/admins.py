from app.api.responses import AdminResponse
from fastapi import APIRouter
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.error_handling import execute
from app.api.schemas import AdminCreate, AdminUpdate
from app.api.security import get_db, current_admin
from app.businesslogic.admin_logic import AdminLogic

router = APIRouter()


@router.get("/admins/me", tags=["Администраторы"], response_model=AdminResponse)
def admin_me(admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    return execute(AdminLogic(db).get_admin, admin_id)


@router.post("/admins", status_code=201, tags=["Администраторы"], response_model=AdminResponse)
def create_admin(data: AdminCreate, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    return execute(AdminLogic(db).create_admin, admin_id, **data.model_dump())


@router.patch("/admins/me", tags=["Администраторы"], response_model=AdminResponse)
def update_admin(data: AdminUpdate, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    fields = data.model_dump(exclude_unset=True)
    if "can_create_admins" in fields:
        raise HTTPException(403, "Нельзя самостоятельно изменять полномочия")
    return execute(AdminLogic(db).update_admin, admin_id, **fields)


@router.delete("/admins/{target_id}", tags=["Администраторы"])
def delete_admin(target_id: int, admin_id: int = Depends(current_admin), db: Session = Depends(get_db)):
    return execute(AdminLogic(db).delete_admin, admin_id, target_id)
