from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User

class UserCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, user: User) -> User:
        self.session.add(user)
        self.session.flush()

        return user

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_username(self, username: str) -> User | None:
        return self.session.scalar(select(User).where(User.username == username))

    def get_by_email(self, email: str) -> User | None:
        return self.session.scalar(select(User).where(User.email == email))

    def get_all(self) -> list[User]:
        return list(self.session.scalars(select(User).order_by(User.id)).all())

    def update(self, user: User, **fields) -> User:
        allowed_fields = {"username", "email", "password_hash", "nickname", "avatar_url", "description"}

        for field, value in fields.items():
            if field not in allowed_fields:
                raise ValueError(f"Поле {field} нельзя изменять через UserCRUD.update")
            setattr(user, field, value)
        self.session.flush()

        return user

    def deactivate(self, user: User) -> User:
        user.is_active = False
        self.session.flush()

        return user

    def activate(self, user: User) -> User:
        user.is_active = True
        self.session.flush()

        return user
