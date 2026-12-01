from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Give every index, unique key, foreign key and primary key a predictable name.
# Migrations can then find and drop a constraint by name later.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

class Base(DeclarativeBase):
    """Parent class for every ORM model. It collects all table definitions."""
    metadata = MetaData(naming_convention=NAMING_CONVENTION)