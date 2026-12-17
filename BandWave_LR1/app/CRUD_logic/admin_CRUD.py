from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.admin import Admin

class AdminCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, admin: Admin) -> Admin:
        self.session.add(admin)
        self.session.flush()
        return admin

    def get_by_id(self, admin_id: int) -> Admin | None:
        return self.session.get(Admin, admin_id)

    def get_by_email(self, email: str) -> Admin | None:
        return self.session.scalar(select(Admin).where(Admin.email == email))

    def get_all(self) -> list[Admin]:
        return list(self.session.scalars(select(Admin).order_by(Admin.id)).all())

    def exists_any(self) -> bool:
        return self.session.scalar(select(Admin.id).limit(1)) is not None

    def update(self, admin: Admin, **fields) -> Admin:
        allowed_fields = {"email", "password_hash", "name", "can_create_admins"}

        for field, value in fields.items():
            if field not in allowed_fields:
                raise ValueError(f"Поле {field} нельзя изменять через AdminCRUD.update")
            setattr(admin, field, value)
        self.session.flush()

        return admin

    def delete(self, admin: Admin) -> None:
        self.session.delete(admin)
        self.session.flush()
