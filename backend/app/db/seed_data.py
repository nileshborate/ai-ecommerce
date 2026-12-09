from decimal import Decimal

CATEGORIES = [
    ("Electronics", "electronics", None),
    ("Stationery", "stationery", None),
    ("Fashion", "fashion", None),
    ("Home & Kitchen", "home-kitchen", None),
    ("Books", "books", None),
    ("Sports & Fitness", "sports-fitness", None),
    ("Audio", "audio", "electronics"),
    ("Computer Accessories", "computer-accessories", "electronics"),
]

# Items that belong to a subcategory instead of the main category.
SUBCATEGORY = {
    "Bluetooth Earbuds": "audio",
    "Wireless Mouse": "computer-accessories",
    "Mechanical Keyboard": "computer-accessories",
    "USB-C Hub": "computer-accessories",
    "27-inch Monitor": "computer-accessories",
}

CATALOG = [
    ("electronics", "ELEC", ["Logitech", "HP", "Boat", "Dell", "Samsung"],
    ["Wireless Mouse", "Mechanical Keyboard", "Bluetooth Earbuds", "USB-C Hub", "27-inch Monitor"], 1499),
    ("stationery", "STAT", ["Classmate", "Cello", "Camlin", "Navneet", "Faber-Castell"],
    ["Spiral Notebook", "Gel Pen Pack", "Geometry Box", "Sticky Notes", "Colour Pencils"], 149),
    ("fashion", "FASH", ["Levi's", "Puma", "Allen Solly", "Bata", "Fastrack"],
    ["Denim Jeans", "Running Shoes", "Formal Shirt", "Leather Belt", "Analog Watch"], 1299),
    ("home-kitchen", "HOME", ["Prestige", "Milton", "Pigeon", "Borosil", "Philips"],
    ["Pressure Cooker", "Steel Water Bottle", "Non-stick Pan", "Glass Lunch Box", "Electric Kettle"], 899),
    ("books", "BOOK", ["O'Reilly", "Pearson", "Penguin", "McGraw Hill", "Packt"],
    ["Python Crash Course", "Clean Code", "Data Structures", "SQL Fundamentals", "System Design"], 499),
    ("sports-fitness", "SPRT", ["Nivia", "Cosco", "Yonex", "Decathlon", "Boldfit"],
    ["Yoga Mat", "Football", "Badminton Racket", "Dumbbell Set", "Skipping Rope"], 699),
]

def demo_products() -> list[dict]:
    """120 products. The same input always gives the same output (no random)."""
    products = []
    for slug, prefix, brands, items, base in CATALOG:
        n = 0
        for b, brand in enumerate(brands):
            for i, item in enumerate(items):
                if (b + i) % 5 == 4:      # 4 of 5 brand/item pairs -> 20 products per category
                    continue
                n += 1
                price = Decimal(base) * Decimal(80 + (b * 7 + i * 11) % 60) / 100
                price = price.quantize(Decimal("1")) - Decimal("0.01")    # 1199.00 -> 1198.99 style
                discount = (b + i * 2) % 5 * 10                            # 0, 10, 20, 30, 40 %
                mrp = (price * 100 / (100 - discount)).quantize(Decimal("1")) if discount else price
                products.append({
                    "sku": f"{prefix}-{n:03d}",
                    "name": f"{brand} {item}",
                    "brand": brand,
                    "description": f"{item} by {brand}.",
                    "price": price,
                    "mrp": max(mrp, price),
                    "stock": (b * 13 + i * 7) % 60,
                    "rating": Decimal((30 + (b * 3 + i * 5) % 21)) / 10,       # 3.0 – 5.0
                    "rating_count": (b * 97 + i * 53) % 900,
                    "category_slug": SUBCATEGORY.get(item, slug),
                })
    return products

def demo_images(sku: str, name: str) -> list[dict]:
    """Two placeholder pictures per product. Real photos go to cloud storage (S3) later."""
    return [
        {"url": f"https://placehold.co/600x600/png?text={sku}", "alt_text": f"{name} - front"},
        {"url": f"https://placehold.co/600x600/png?text={sku}-2", "alt_text": f"{name} - side"},
    ]