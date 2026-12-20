from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.release import Release

class ReleaseCRUD:
    def __init__(self, session: Session):
        self.session = session

    def create(self, release: Release) -> Release:
        self.session.add(release)
        self.session.flush()

        return release

    def get_by_id(self, release_id: int) -> Release | None:
        return self.session.get(Release, release_id)

    def get_by_artist(self, artist_id: int) -> list[Release]:
        stmt = select(Release).where(Release.artist_id == artist_id).order_by(Release.id)

        return list(self.session.scalars(stmt).all())

    def get_all(self) -> list[Release]:
        return list(self.session.scalars(select(Release).order_by(Release.id)).all())

    def update(self, release: Release, **fields) -> Release:
        allowed_fields = {"title", "description", "cover_url", "release_type"}

        for field, value in fields.items():
            if field not in allowed_fields:
                raise ValueError(f"Поле {field} нельзя изменять через ReleaseCRUD.update")
            setattr(release, field, value)
        self.session.flush()

        return release

    def deactivate(self, release: Release) -> Release:
        release.is_available = False
        self.session.flush()

        return release

    def activate(self, release: Release) -> Release:
        release.is_available = True
        self.session.flush()

        return release
