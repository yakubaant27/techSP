from app.businesslogic.errors import NotFoundError
from sqlalchemy.orm import Session

from app.CRUD_logic.artist_CRUD import ArtistCRUD
from app.CRUD_logic.subscription_CRUD import SubscriptionCRUD
from app.CRUD_logic.user_CRUD import UserCRUD

class SubscriptionLogic:
    def __init__(self, session: Session):
        self.session = session
        self.subscription_crud = SubscriptionCRUD(session)
        self.artist_crud = ArtistCRUD(session)
        self.user_crud = UserCRUD(session)

    def subscribe(self, user_id: int, artist_id: int):
        user = self.user_crud.get_by_id(user_id)
        if user is None or not user.is_active:
            raise NotFoundError("Активный пользователь не найден")

        artist = self.artist_crud.get_by_id(artist_id)
        if artist is None or not artist.is_available:
            raise NotFoundError("Доступный артист не найден")

        if self.subscription_crud.exists(user_id, artist_id):
            raise ValueError("Пользователь уже подписан на этого артиста")

        try:
            subscription = self.subscription_crud.create(user_id, artist_id)
            self.session.commit()

            return subscription

        except Exception:
            self.session.rollback()
            raise

    def unsubscribe(self, user_id: int, artist_id: int) -> None:
        if not self.subscription_crud.exists(user_id, artist_id):
            raise ValueError("Пользователь не подписан на этого артиста")

        try:
            self.subscription_crud.delete(user_id, artist_id)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

    def is_subscribed(self, user_id: int, artist_id: int) -> bool:
        return self.subscription_crud.exists(user_id, artist_id)

    def get_user_subscriptions(self, user_id: int):
        return self.subscription_crud.get_user_subscriptions(user_id)

    def get_artist_subscribers(self, artist_id: int):
        return self.subscription_crud.get_artist_subscribers(artist_id)

    def count_artist_subscribers(self, artist_id: int) -> int:
        return self.subscription_crud.count_artist_subscribers(artist_id)
