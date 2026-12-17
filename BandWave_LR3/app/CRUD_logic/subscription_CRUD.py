from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.subscription import Subscription
from app.models.user import User

class SubscriptionCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, user_id: int, artist_id: int) -> Subscription:
        subscription = Subscription(user_id=user_id, artist_id=artist_id)
        self.session.add(subscription)
        self.session.flush()

        return subscription

    def get(self, user_id: int, artist_id: int) -> Subscription | None:
        return self.session.get(Subscription, (user_id, artist_id))

    def exists(self, user_id: int, artist_id: int) -> bool:
        return self.get(user_id, artist_id) is not None

    def delete(self, user_id: int, artist_id: int) -> None:
        subscription = self.get(user_id, artist_id)

        if subscription is not None:
            self.session.delete(subscription)
            self.session.flush()

    def get_user_subscriptions(self, user_id: int) -> list[Subscription]:
        stmt = select(Subscription).where(Subscription.user_id == user_id).order_by(Subscription.created_at.desc())

        return list(self.session.scalars(stmt).all())

    def get_artist_subscribers(self, artist_id: int) -> list[User]:
        stmt = (select(User).join(Subscription, Subscription.user_id == User.id).where(Subscription.artist_id == artist_id).order_by(User.id))

        return list(self.session.scalars(stmt).all())

    def count_artist_subscribers(self, artist_id: int) -> int:
        stmt = select(func.count()).select_from(Subscription).where(Subscription.artist_id == artist_id)

        return int(self.session.scalar(stmt) or 0)
