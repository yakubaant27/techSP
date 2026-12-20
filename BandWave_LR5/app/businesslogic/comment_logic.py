from app.businesslogic.errors import NotFoundError
from sqlalchemy.orm import Session

from app.CRUD_logic.comment_CRUD import (ReleaseCommentCRUD, ReleaseCommentLikeCRUD, TrackCommentCRUD, TrackCommentLikeCRUD)
from app.CRUD_logic.release_CRUD import ReleaseCRUD
from app.CRUD_logic.track_CRUD import TrackCRUD
from app.CRUD_logic.user_CRUD import UserCRUD
from app.models.release_comment import ReleaseComment
from app.models.track_comment import TrackComment

class CommentLogic:
    def __init__(self, session: Session):
        self.session = session
        self.track_comment_crud = TrackCommentCRUD(session)
        self.track_comment_like_crud = TrackCommentLikeCRUD(session)
        self.release_comment_crud = ReleaseCommentCRUD(session)
        self.release_comment_like_crud = ReleaseCommentLikeCRUD(session)
        self.track_crud = TrackCRUD(session)
        self.release_crud = ReleaseCRUD(session)
        self.user_crud = UserCRUD(session)

    def _check_user(self, user_id: int):
        user = self.user_crud.get_by_id(user_id)
        if user is None or not user.is_active:
            raise NotFoundError("Активный пользователь не найден")

        return user

    def create_track_comment(self, user_id: int, track_id: int, text: str) -> TrackComment:
        self._check_user(user_id)

        track = self.track_crud.get_by_id(track_id)
        if track is None or not track.is_available:
            raise NotFoundError("Доступный трек не найден")

        if not text.strip():
            raise ValueError("Комментарий не может быть пустым")

        try:
            comment = TrackComment(user_id=user_id, track_id=track_id, text=text.strip())
            self.track_comment_crud.create(comment)
            self.session.commit()
            self.session.refresh(comment)

            return comment

        except Exception:
            self.session.rollback()
            raise

    def reply_to_track_comment(self, user_id: int, parent_comment_id: int, text: str) -> TrackComment:
        self._check_user(user_id)

        parent = self.track_comment_crud.get_by_id(parent_comment_id)
        if parent is None:
            raise NotFoundError("Родительский комментарий не найден")

        if not text.strip():
            raise ValueError("Комментарий не может быть пустым")

        try:
            comment = TrackComment(user_id=user_id, track_id=parent.track_id, parent_comment_id=parent.id, text=text.strip())
            self.track_comment_crud.create(comment)
            self.session.commit()
            self.session.refresh(comment)

            return comment

        except Exception:
            self.session.rollback()
            raise

    def get_track_comments(self, track_id: int):
        return self.track_comment_crud.get_by_track(track_id)

    def update_track_comment(self, user_id: int, comment_id: int, text: str) -> TrackComment:
        comment = self.track_comment_crud.get_by_id(comment_id)

        if comment is None:
            raise NotFoundError("Комментарий не найден")

        if comment.user_id != user_id:
            raise PermissionError("Нельзя редактировать чужой комментарий")

        if not text.strip():
            raise ValueError("Комментарий не может быть пустым")

        try:
            comment = self.track_comment_crud.update_text(comment, text.strip())
            self.session.commit()
            self.session.refresh(comment)
            return comment

        except Exception:
            self.session.rollback()
            raise

    def delete_track_comment(self, user_id: int, comment_id: int) -> None:
        comment = self.track_comment_crud.get_by_id(comment_id)

        if comment is None:
            raise NotFoundError("Комментарий не найден")

        if comment.user_id != user_id:
            raise PermissionError("Нельзя удалять чужой комментарий")

        try:
            self.track_comment_crud.delete(comment)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

    def like_track_comment(self, user_id: int, comment_id: int):
        self._check_user(user_id)

        if self.track_comment_crud.get_by_id(comment_id) is None:
            raise NotFoundError("Комментарий не найден")

        if self.track_comment_like_crud.exists(user_id, comment_id):
            raise ValueError("Лайк этому комментарию уже поставлен")

        try:
            like = self.track_comment_like_crud.create(user_id, comment_id)
            self.session.commit()
            return like

        except Exception:
            self.session.rollback()
            raise

    def unlike_track_comment(self, user_id: int, comment_id: int) -> None:
        if not self.track_comment_like_crud.exists(user_id, comment_id):
            raise NotFoundError("Лайк комментарию не найден")

        try:
            self.track_comment_like_crud.delete(user_id, comment_id)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise

    def create_release_comment(self, user_id: int, release_id: int, text: str) -> ReleaseComment:
        self._check_user(user_id)

        release = self.release_crud.get_by_id(release_id)
        if release is None or not release.is_available:
            raise NotFoundError("Доступный релиз не найден")

        if not text.strip():
            raise ValueError("Комментарий не может быть пустым")

        try:
            comment = ReleaseComment(user_id=user_id, release_id=release_id, text=text.strip())
            self.release_comment_crud.create(comment)
            self.session.commit()
            self.session.refresh(comment)
            return comment

        except Exception:
            self.session.rollback()
            raise

    def reply_to_release_comment(self, user_id: int, parent_comment_id: int, text: str) -> ReleaseComment:
        self._check_user(user_id)

        parent = self.release_comment_crud.get_by_id(parent_comment_id)
        if parent is None:
            raise NotFoundError("Родительский комментарий не найден")

        if not text.strip():
            raise ValueError("Комментарий не может быть пустым")

        try:
            comment = ReleaseComment(user_id=user_id, release_id=parent.release_id, parent_comment_id=parent.id, text=text.strip())
            self.release_comment_crud.create(comment)
            self.session.commit()
            self.session.refresh(comment)

            return comment

        except Exception:
            self.session.rollback()
            raise

    def get_release_comments(self, release_id: int):
        return self.release_comment_crud.get_by_release(release_id)

    def update_release_comment(self, user_id: int, comment_id: int, text: str) -> ReleaseComment:
        comment = self.release_comment_crud.get_by_id(comment_id)

        if comment is None:
            raise NotFoundError("Комментарий не найден")

        if comment.user_id != user_id:
            raise PermissionError("Нельзя редактировать чужой комментарий")

        if not text.strip():
            raise ValueError("Комментарий не может быть пустым")

        try:
            comment = self.release_comment_crud.update_text(comment, text.strip())
            self.session.commit()
            self.session.refresh(comment)

            return comment

        except Exception:
            self.session.rollback()
            raise

    def delete_release_comment(self, user_id: int, comment_id: int) -> None:
        comment = self.release_comment_crud.get_by_id(comment_id)

        if comment is None:
            raise NotFoundError("Комментарий не найден")

        if comment.user_id != user_id:
            raise PermissionError("Нельзя удалять чужой комментарий")

        try:
            self.release_comment_crud.delete(comment)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def like_release_comment(self, user_id: int, comment_id: int):
        self._check_user(user_id)

        if self.release_comment_crud.get_by_id(comment_id) is None:
            raise NotFoundError("Комментарий не найден")

        if self.release_comment_like_crud.exists(user_id, comment_id):
            raise ValueError("Лайк этому комментарию уже поставлен")

        try:
            like = self.release_comment_like_crud.create(user_id, comment_id)
            self.session.commit()
            return like

        except Exception:
            self.session.rollback()
            raise

    def unlike_release_comment(self, user_id: int, comment_id: int) -> None:
        if not self.release_comment_like_crud.exists(user_id, comment_id):
            raise NotFoundError("Лайк комментарию не найден")

        try:
            self.release_comment_like_crud.delete(user_id, comment_id)
            self.session.commit()

        except Exception:
            self.session.rollback()
            raise
