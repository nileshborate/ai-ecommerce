# ShopSphere backend application package.

# Import every model here so Base.metadata knows all tables.
from .category import Category
from .product import Product
 
__all__ = ["Category", "Product"]