import argparse
from getpass import getpass

from app.api.database import get_session_factory
from app.businesslogic.admin_logic import AdminLogic


def main():
    parser = argparse.ArgumentParser(description="Создать первого администратора локально")
    parser.add_argument("--email", required=True)
    parser.add_argument("--name", required=True)
    args = parser.parse_args()
    password = getpass("Пароль администратора: ")
    with get_session_factory()() as session:
        admin = AdminLogic(session).bootstrap_admin(args.email, password, args.name)
        print(f"Создан администратор ID={admin.id}")


if __name__ == "__main__":
    main()
