from sqlalchemy import create_engine, text
 
from ..core.config import settings

# One engine for the whole application. It manages a pool of connections.
# pool_pre_ping=True checks a connection before using it (handles restarts).
engine = create_engine(settings.database_url, pool_pre_ping=True)

def get_database_version() -> str:
    """Open a connection, run a tiny query and return the PostgreSQL version."""
    with engine.connect() as connection:
        return connection.execute(text("SELECT version()")).scalar_one()