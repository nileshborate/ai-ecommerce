from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import Category
from ..repositories import category_repository as repo
from ..schemas.category import CategoryCreate, CategoryMove, CategoryTree

def list_categories(db: Session) -> list[Category]:
    return repo.all_categories(db)

def get_tree(db: Session) -> list[CategoryTree]:
    """Whole tree from ONE query: load every category, then link them in Python."""
    categories = repo.all_categories(db)
    nodes = {c.id: CategoryTree(id=c.id, name=c.name, slug=c.slug) for c in categories}
    roots: list[CategoryTree] = []
    for c in categories:                       # already sorted by name
        if c.parent_id is None:
            roots.append(nodes[c.id])
        else:
            nodes[c.parent_id].children.append(nodes[c.id])
    return roots

def _get_category(db: Session, category_id: int) -> Category:
    category = repo.get(db, category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category

def _ensure_parent(db: Session, parent_id: int | None) -> Category | None:
    if parent_id is None:
        return None
    parent = repo.get(db, parent_id)
    if parent is None:
        raise HTTPException(status_code=422, detail="Parent category does not exist")
    return parent

def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name or slug already exists")

def create_category(db: Session, payload: CategoryCreate) -> Category:
    _ensure_parent(db, payload.parent_id)
    if repo.get_by_slug_or_name(db, payload.slug, payload.name) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name or slug already exists")
    category = Category(**payload.model_dump())
    db.add(category)
    _commit(db)
    db.refresh(category)
    return category

def move_category(db: Session, category_id: int, payload: CategoryMove) -> Category:
    """Give a category a new parent (or none). The tree must never get a loop."""
    category = _get_category(db, category_id)
    parent = _ensure_parent(db, payload.parent_id)
    # Walk UP from the new parent to the top. Meeting the category itself means:
    # its own parent, or one of its own children -> a loop.
    node = parent
    while node is not None:
        if node.id == category.id:
            raise HTTPException(status_code=422, detail="A category cannot be moved under itself or its own child")
        node = node.parent
    category.parent_id = payload.parent_id
    _commit(db)
    db.refresh(category)
    return category