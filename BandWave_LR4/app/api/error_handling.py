from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.businesslogic.errors import NotFoundError


def execute(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    except IntegrityError as exc:
        raise HTTPException(409, "Нарушено ограничение целостности базы данных") from exc
