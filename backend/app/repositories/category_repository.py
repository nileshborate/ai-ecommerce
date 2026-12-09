from sqlalchemy import Select, select
from sqlalchemy.orm import Session, aliased

from ..models import Category

def all_categories(db: Session) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.name)))

def get(db: Session, category_id: int) -> Category | None:
    return db.get(Category, category_id)

def get_by_slug_or_name(db: Session, slug: str, name: str) -> Category | None:
    return db.scalar(select(Category).where((Category.slug == slug) | (Category.name == name)))

def subtree_ids(slug: str) -> Select:
    """SELECT the id of a category AND of all its children, grandchildren, ...
 
    A recursive CTE (WITH RECURSIVE) walks down the tree inside the database:
      1. start:  the category with this slug
      2. repeat: categories whose parent_id is an id already found
    """
    tree = select(Category.id).where(Category.slug == slug).cte("category_tree", recursive=True)
    child = aliased(Category)
    tree = tree.union_all(select(child.id).where(child.parent_id == tree.c.id))
    return select(tree.c.id)