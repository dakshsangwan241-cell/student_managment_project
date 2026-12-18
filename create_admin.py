"""Create a staff or administrator login without storing plaintext passwords."""

import getpass

import mysql.connector

from config import Config
from controllers.auth_controller import AuthController
from models.database import Database


def main() -> int:
    try:
        if not Config.DB_PASSWORD_CONFIGURED:
            Config.DB_PASSWORD = getpass.getpass("MySQL password: ")
        Database().test_connection()
        username = input("Username: ").strip()
        full_name = input("Full name: ").strip()
        role = input("Role (admin/staff) [admin]: ").strip().lower() or "admin"
        password = getpass.getpass("Password (minimum 10 characters): ")
        confirmation = getpass.getpass("Confirm password: ")
        if password != confirmation:
            print("Passwords do not match.")
            return 1
        user_id = AuthController().create_user(username, password, full_name, role)
    except (ValueError, mysql.connector.Error) as error:
        print(f"Could not create account: {error}")
        return 1

    print(f"Created {role} account {username!r} (user ID {user_id}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
