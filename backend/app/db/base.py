from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """Parent class for every ORM model. It collects all table definitions."""