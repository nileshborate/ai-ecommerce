from ..schemas.product import Product

INITIAL_PRODUCTS = [
      Product(id=1, sku="MOUSE-001", name="Wireless Mouse", price=799.0,category="Electronics", in_stock=True),
      Product(id=2, sku="NOTE-001", name="Notebook", price=149.0,category="Stationery", in_stock=True),
      Product(id=3, sku="CABLE-001", name="USB-C Cable", price=399.0,category="Electronics", in_stock=False),
  ]

PRODUCTS = [p.model_copy(deep=True) for p in INITIAL_PRODUCTS]

def reset_products() -> None:
    """Restore the starting data (used by tests)."""
    PRODUCTS[:] = [p.model_copy(deep=True) for p in INITIAL_PRODUCTS]