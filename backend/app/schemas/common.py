from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    """One page of results plus the numbers a UI needs for page buttons."""

    items: list[T]
    total: int   # all matching rows, not only this page
    page: int
    size: int
    pages: int   # total pages = ceil(total / size)