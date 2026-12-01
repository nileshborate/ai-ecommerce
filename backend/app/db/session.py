from collections.abc import Generator
 
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker
 
from ..core.config import settings

# One engine for the whole application. It manages a pool of connections.
# pool_pre_ping=True checks a connection before using it (handles restarts).
engine = create_engine(settings.database_url, pool_pre_ping=True)

# A factory that creates new Session objects bound to our engine.
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

def get_database_version() -> str:
    """Open a connection, run a tiny query and return the PostgreSQL version."""
    with engine.connect() as connection:
        return connection.execute(text("SELECT version()")).scalar_one()

def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency: one database session per request, always closed."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()