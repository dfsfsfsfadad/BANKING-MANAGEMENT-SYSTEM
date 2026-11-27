from getpass import getpass
from sqlalchemy.exc import IntegrityError
from backend.services.auth import create_user


def main():
    username = input("Admin username: ")
    password = getpass("Password (minimum 12 characters): ")
    confirmation = getpass("Confirm password: ")

    if password != confirmation:
        raise SystemExit("Passwords do not match")

    try:
        user_id = create_user(username, password, "admin")
        print(f"Admin created. ID: {user_id}")
    except ValueError as error:
        raise SystemExit(str(error))
    except IntegrityError:
        raise SystemExit("Username already exists")


if __name__ == "__main__":
    main()
