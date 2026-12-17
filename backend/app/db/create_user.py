"""Create a user from the terminal (until the sign-up endpoint in Episode 028).
Run from the repository root:
    python -m backend.app.db.create_user --email nilesh@example.com --name "Nilesh Borate"
    python -m backend.app.db.create_user --email admin@example.com --name "Store Admin" --admin
The password is asked with getpass: hidden while typing, never in shell history.
"""
import argparse
from getpass import getpass
from fastapi import HTTPException
from ..models import Role
from ..services.user_service import create_user
from .session import SessionLocal

def main() -> None:
    parser = argparse.ArgumentParser(description="Create a ShopSphere user")
    parser.add_argument("--email", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--mobile")
    parser.add_argument("--admin", action="store_true", help="create an admin instead of a customer")
    args = parser.parse_args()

    password = getpass("Password: ")
    if password != getpass("Repeat password: "):
        raise SystemExit("Passwords do not match")

    with SessionLocal() as db:
        try:
            user = create_user(db, email=args.email, full_name=args.name, password=password, mobile=args.mobile,role=Role.ADMIN if args.admin else Role.CUSTOMER,verified=True)   # Episode 034: made by us in the terminal = trusted
        except HTTPException as exc:
            raise SystemExit(exc.detail)
    print(f"User created: id={user.id} email={user.email} role={user.role}")

if __name__ == "__main__":
    main()