from app.businesslogic.errors import NotFoundError
import hashlib
import os

from sqlalchemy.orm import Session

from app.CRUD_logic.admin_CRUD import AdminCRUD
from app.models.admin import Admin

class AdminLogic:
    def __init__(self, session: Session):
        self.session = session
        self.admin_crud = AdminCRUD(session)

    @staticmethod
    def _hash_password(password: str) -> str:
        if len(password) < 6:
            raise ValueError("Пароль должен содержать не менее 6 символов")

        salt = os.urandom(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
        return f"pbkdf2_sha256${salt.hex()}${digest.hex()}"

    def bootstrap_admin(self, email: str, password: str, name: str) -> Admin:
        if self.admin_crud.exists_any():
            raise ValueError("Первый администратор уже создан")

        try:
            admin = Admin(email=email, password_hash=self._hash_password(password), name=name, can_create_admins=True)

            self.admin_crud.create(admin)
            self.session.commit()
            self.session.refresh(admin)
            return admin

        except Exception:
            self.session.rollback()
            raise

    def create_admin(self, requester_admin_id: int, email: str, password: str, name: str, can_create_admins: bool = False) -> Admin:
        requester = self.get_admin(requester_admin_id)

        if not requester.can_create_admins:
            raise PermissionError("У администратора нет права создавать других администраторов")

        if self.admin_crud.get_by_email(email) is not None:
            raise ValueError("Администратор с таким email уже существует")

        try:
            admin = Admin(email=email, password_hash=self._hash_password(password), name=name, can_create_admins=can_create_admins)

            self.admin_crud.create(admin)
            self.session.commit()
            self.session.refresh(admin)
            return admin

        except Exception:
            self.session.rollback()
            raise

    def get_admin(self, admin_id: int) -> Admin:
        admin = self.admin_crud.get_by_id(admin_id)
        if admin is None:
            raise NotFoundError("Администратор не найден")

        return admin

    def update_admin(self, admin_id: int, **fields) -> Admin:
        admin = self.get_admin(admin_id)

        if "email" in fields:
            existing = self.admin_crud.get_by_email(fields["email"])

            if existing is not None and existing.id != admin.id:
                raise ValueError("Администратор с таким email уже существует")

        if "password" in fields:
            fields["password_hash"] = self._hash_password(fields.pop("password"))

        try:
            admin = self.admin_crud.update(admin, **fields)
            self.session.commit()
            self.session.refresh(admin)
            return admin

        except Exception:
            self.session.rollback()
            raise

    def delete_admin(self, requester_admin_id: int, admin_id: int) -> None:
        requester = self.get_admin(requester_admin_id)

        if not requester.can_create_admins:
            raise PermissionError("У администратора нет права удалять других администраторов")

        if requester_admin_id == admin_id:
            raise ValueError("Администратор не может удалить сам себя")

        admin = self.get_admin(admin_id)

        try:
            self.admin_crud.delete(admin)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise
