"""Change a user's role from the terminal (Episode 032).

This is how the FIRST admin is made: nobody is admin yet, so no API call
could do it. Only someone who can run commands on the server can.
Run from the repository root:
    python -m backend.app.db.set_role --email priya@example.com --role admin
    python -m backend.app.db.set_role --email priya@example.com --role customer
"""
import argparse

from fastapi import HTTPException

from ..models import Role
from ..services.user_service import set_role
from .session import SessionLocal

def main() -> None:
    parser = argparse.ArgumentParser(description="Change a ShopSphere user's role")
    parser.add_argument("--email", required=True)
    parser.add_argument("--role", required=True, choices=[r.value for r in Role])
    args = parser.parse_args()

    with SessionLocal() as db:
        try:
            user = set_role(db, args.email, Role(args.role))
        except HTTPException as exc:
            raise SystemExit(exc.detail)
    print(f"Role changed: id={user.id} email={user.email} role={user.role}")


if __name__ == "__main__":
    main()