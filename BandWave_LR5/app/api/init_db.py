from app.api.database import get_session_factory
from app.models.base import Base
import app.models


def main():
    engine = get_session_factory().kw["bind"]
    Base.metadata.create_all(engine, checkfirst=True)
    print("Таблицы существуют или созданы. Данные не удалялись.")


if __name__ == "__main__":
    main()
