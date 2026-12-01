"""Create all tables once (temporary: Alembic migrations replace this next episode).
 
Run from the repository root:
    python -m backend.app.db.create_tables
"""
from .. import models  # noqa: F401  (registers Category and Product on Base)
from .base import Base
from .session import engine
 
 
def main() -> None:
    Base.metadata.create_all(bind=engine)
    print("Tables created:", ", ".join(Base.metadata.tables))
 
 
if __name__ == "__main__":
    main()