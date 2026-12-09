"""Usage:
    python -m app.cli add-user zoie --role member
    python -m app.cli set-password zoie
"""
import argparse
import getpass
import sys

from sqlalchemy import select

from app.db import SessionLocal
from app.models import Role, User
from app.services.auth import hash_password, normalize_name, set_password

MIN_PASSWORD_LENGTH = 12


def _ask_password() -> str:
    password = getpass.getpass("Password: ")
    if password != getpass.getpass("Again: "):
        sys.exit("Passwords don't match.")
    if len(password) < MIN_PASSWORD_LENGTH:
        sys.exit(f"Use at least {MIN_PASSWORD_LENGTH} characters.")
    return password


def add_user(name: str, role: Role) -> None:
    name = normalize_name(name)
    with SessionLocal() as db:
        if db.scalar(select(User).where(User.name == name)):
            sys.exit(f"{name} already exists.")
        password = _ask_password()
        db.add(User(name=name, password_hash=hash_password(password), role=role))
        db.commit()
    print(f"Added {name} ({role.value}).")


def set_password_cmd(name: str) -> None:
    name = normalize_name(name)
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.name == name))
        if user is None:
            sys.exit(f"No user named {name}.")
        set_password(db, user, _ask_password())
    print(f"Updated {name}.")


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    commands = parser.add_subparsers(dest="command", required=True)

    add_user_parser = commands.add_parser("add-user", help="create an account")
    add_user_parser.add_argument("name")
    add_user_parser.add_argument("--role", choices=[r.value for r in Role], required=True)

    set_password_parser = commands.add_parser("set-password", help="change a password, logs them out everywhere")
    set_password_parser.add_argument("name")

    args = parser.parse_args()
    if args.command == "add-user":
        add_user(args.name, Role(args.role))
    elif args.command == "set-password":
        set_password_cmd(args.name)


if __name__ == "__main__":
    main()
