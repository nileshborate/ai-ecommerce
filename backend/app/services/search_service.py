"""Episode 048: the search box suggestions and the "no results" help."""
from sqlalchemy.orm import Session
 
from ..repositories import product_repository, search_repository as repo
from ..schemas.product import ProductRead, make_slug
from ..schemas.search import (
    CategorySuggestion,
    PopularCategory,
    ProductSuggestion,
    SearchHelp,
    SearchSuggestions,
)
 
CATEGORY_LIMIT = 3   # a dropdown is small: a few of each kind is enough
BRAND_LIMIT = 3
HELP_CATEGORIES = 8
HELP_PRODUCTS = 8
 
 
def to_suggestion(p) -> ProductSuggestion:
    main = next((img.url for img in p.images if img.is_main), None)
    return ProductSuggestion(id=p.id, name=p.name, slug=make_slug(p.name), brand=p.brand,
                             price=p.price, image_url=main)
 
 
def get_suggestions(db: Session, q: str, limit: int) -> SearchSuggestions:
    q = " ".join(q.split())   # "  boat   ear " → "boat ear"
    return SearchSuggestions(
        query=q,
        products=[to_suggestion(p) for p in repo.suggest_products(db, q, limit)],
        categories=[CategorySuggestion(name=c.name, slug=c.slug)
                    for c in repo.suggest_categories(db, q, CATEGORY_LIMIT)],
        brands=repo.suggest_brands(db, q, BRAND_LIMIT),
    )
 
 
def get_help(db: Session) -> SearchHelp:
    return SearchHelp(
        categories=[PopularCategory(name=c.name, slug=c.slug, product_count=n)
                    for c, n in repo.popular_categories(db, HELP_CATEGORIES)],
        products=[ProductRead.model_validate(p)
                  for p in product_repository.best_sellers(db, HELP_PRODUCTS)],
    )