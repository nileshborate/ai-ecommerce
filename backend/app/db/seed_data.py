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

# Episode 047: what the product page shows under the price — a short text, bullet points and
# the specifications table — for each kind of item. The brand is added per product.
ITEM_INFO = {
    "Wireless Mouse": ("A quiet wireless mouse that fits either hand, for office work and study.",
        ["Silent clicks", "2.4 GHz USB receiver, up to 10 m", "Battery lasts up to 12 months"],
        [("Connection", "2.4 GHz wireless (USB receiver)"), ("DPI", "1000 / 1600"), ("Buttons", "3"),
         ("Battery", "1 x AA"), ("Weight", "75 g"), ("Warranty", "1 year")]),
    "Mechanical Keyboard": ("A full-size mechanical keyboard with tactile keys and white backlight.",
        ["Tactile mechanical switches", "White LED backlight", "Anti-ghosting on all keys"],
        [("Layout", "Full size, 104 keys"), ("Switches", "Tactile (brown)"), ("Backlight", "White LED"),
         ("Connection", "USB-C cable, 1.5 m"), ("Weight", "980 g"), ("Warranty", "1 year")]),
    "Bluetooth Earbuds": ("True wireless earbuds with clear calls and a pocket-size charging case.",
        ["Up to 40 hours with the case", "Fast charge: 10 min = 2 hours", "IPX4 sweat resistant"],
        [("Bluetooth", "5.3"), ("Playback", "Up to 40 hours (with case)"), ("Charging", "USB-C"),
         ("Water resistance", "IPX4"), ("Microphones", "4, with noise reduction"), ("Warranty", "1 year")]),
    "USB-C Hub": ("One USB-C port becomes seven: HDMI, USB, SD card and charging for your laptop.",
        ["7 ports in 1", "4K HDMI at 30 Hz", "100 W pass-through charging"],
        [("Ports", "HDMI, 3 x USB-A, SD, microSD, USB-C PD"), ("HDMI", "4K at 30 Hz"),
         ("Charging", "Up to 100 W pass-through"), ("Body", "Aluminium"), ("Cable", "15 cm"), ("Warranty", "1 year")]),
    "27-inch Monitor": ("A 27-inch IPS monitor with thin borders, for work, films and light gaming.",
        ["27-inch Full HD IPS panel", "75 Hz, 5 ms", "Eye-care: low blue light, no flicker"],
        [("Screen", "27 inch IPS"), ("Resolution", "1920 x 1080 (Full HD)"), ("Refresh rate", "75 Hz"),
         ("Ports", "HDMI, VGA"), ("Stand", "Tilt -5° to 20°"), ("Warranty", "3 years")]),
    "Spiral Notebook": ("A spiral notebook with smooth ruled pages that lie flat while you write.",
        ["200 ruled pages", "Lies flat when open", "Hard cover"],
        [("Pages", "200"), ("Ruling", "Single line"), ("Size", "A4"), ("Paper", "70 GSM"), ("Binding", "Spiral")]),
    "Gel Pen Pack": ("Smooth gel pens that dry fast, in a pack for school, college and office.",
        ["Pack of 10", "Quick-dry ink", "Soft grip"],
        [("Pack of", "10"), ("Ink colour", "Blue"), ("Tip", "0.5 mm"), ("Refillable", "Yes")]),
    "Geometry Box": ("Everything for maths class in one metal box.",
        ["Compass, divider, protractor and set squares", "Metal box", "Scale with cm and inch"],
        [("Pieces", "9"), ("Box", "Metal"), ("Scale", "15 cm"), ("Ages", "8 years and up")]),
    "Sticky Notes": ("Bright sticky notes that stick well and come off clean.",
        ["5 colours", "100 sheets each", "Removable, no marks"],
        [("Sheets", "500 (5 x 100)"), ("Size", "76 x 76 mm"), ("Colours", "5")]),
    "Colour Pencils": ("Bright colour pencils with strong leads that do not break easily.",
        ["24 shades", "Break-resistant leads", "Easy to sharpen"],
        [("Shades", "24"), ("Length", "Full size"), ("Ages", "3 years and up")]),
    "Denim Jeans": ("Slim-fit stretch jeans that keep their shape all day.",
        ["Slim fit", "Stretch denim", "Mid rise"],
        [("Fit", "Slim"), ("Fabric", "98% cotton, 2% elastane"), ("Rise", "Mid"), ("Closure", "Zip and button"),
         ("Wash care", "Machine wash cold")]),
    "Running Shoes": ("Light running shoes with a soft cushioned sole for daily runs and walks.",
        ["Lightweight mesh upper", "Cushioned sole", "Non-marking rubber outsole"],
        [("Upper", "Mesh"), ("Sole", "EVA cushioning"), ("Outsole", "Rubber"), ("Closure", "Laces"),
         ("Weight", "260 g (one shoe, UK 8)")]),
    "Formal Shirt": ("A crisp cotton formal shirt that stays neat from morning meetings to evening.",
        ["100% cotton", "Regular fit", "Easy iron"],
        [("Fabric", "100% cotton"), ("Fit", "Regular"), ("Sleeve", "Full"), ("Collar", "Spread"),
         ("Wash care", "Machine wash")]),
    "Leather Belt": ("A genuine leather belt with a classic metal buckle.",
        ["Genuine leather", "Reversible: black and brown", "Adjustable size"],
        [("Material", "Genuine leather"), ("Width", "35 mm"), ("Buckle", "Metal pin buckle")]),
    "Analog Watch": ("A classic analog watch with a clean dial for office and everyday wear.",
        ["Water resistant to 30 m", "Mineral glass", "2-year warranty"],
        [("Display", "Analog"), ("Case", "40 mm, stainless steel"), ("Strap", "Leather"),
         ("Water resistance", "30 m"), ("Warranty", "2 years")]),
    "Pressure Cooker": ("A strong pressure cooker for every Indian kitchen: dal, rice and more.",
        ["5 litre", "Works on gas and induction", "Safety valve + gasket release"],
        [("Capacity", "5 litres"), ("Material", "Aluminium"), ("Induction", "Yes"), ("Lid", "Inner lid"),
         ("Warranty", "5 years")]),
    "Steel Water Bottle": ("A stainless steel bottle that keeps water cold for hours.",
        ["1 litre", "Leak proof", "Keeps cold for 24 hours"],
        [("Capacity", "1 litre"), ("Material", "Stainless steel 304"), ("Insulated", "Yes, double wall")]),
    "Non-stick Pan": ("A non-stick pan that needs very little oil, with a cool-touch handle.",
        ["3-layer non-stick coating", "Induction base", "Cool-touch handle"],
        [("Diameter", "24 cm"), ("Coating", "3-layer non-stick"), ("Induction", "Yes"), ("Warranty", "1 year")]),
    "Glass Lunch Box": ("Glass lunch boxes that go from fridge to microwave.",
        ["Set of 3", "Microwave safe", "Air-tight lids"],
        [("Pieces", "3"), ("Capacity", "400 ml each"), ("Microwave safe", "Yes (without lid)")]),
    "Electric Kettle": ("Boils water in minutes for tea, coffee and instant noodles.",
        ["1.5 litre", "Auto shut-off", "Stainless steel body"],
        [("Capacity", "1.5 litres"), ("Power", "1500 W"), ("Auto shut-off", "Yes"), ("Warranty", "2 years")]),
    "Python Crash Course": ("A hands-on introduction to Python with projects you build step by step.",
        ["For beginners", "Projects: game, charts, web app", "Exercises in every chapter"],
        [("Format", "Paperback"), ("Pages", "544"), ("Language", "English"), ("Level", "Beginner")]),
    "Clean Code": ("How to write code that other people can read, change and test.",
        ["Naming, functions, comments", "Many before/after examples", "A classic for developers"],
        [("Format", "Paperback"), ("Pages", "464"), ("Language", "English"), ("Level", "All levels")]),
    "Data Structures": ("Arrays, lists, trees and graphs explained with clear pictures and code.",
        ["Clear diagrams", "Interview questions", "Code in Python"],
        [("Format", "Paperback"), ("Pages", "420"), ("Language", "English"), ("Level", "Intermediate")]),
    "SQL Fundamentals": ("Learn SQL from SELECT to JOINs and indexes, with real examples.",
        ["SELECT to window functions", "PostgreSQL examples", "Practice questions"],
        [("Format", "Paperback"), ("Pages", "360"), ("Language", "English"), ("Level", "Beginner")]),
    "System Design": ("How large applications are designed: caches, queues, databases and scaling.",
        ["Step-by-step design method", "Real case studies", "Interview preparation"],
        [("Format", "Paperback"), ("Pages", "320"), ("Language", "English"), ("Level", "Advanced")]),
    "Yoga Mat": ("A thick, non-slip yoga mat for yoga, stretching and home workouts.",
        ["6 mm thick", "Non-slip on both sides", "Carry strap included"],
        [("Thickness", "6 mm"), ("Size", "183 x 61 cm"), ("Material", "TPE"), ("Weight", "900 g")]),
    "Football": ("A size 5 football for matches and practice on grass and turf.",
        ["Size 5", "Machine stitched", "Grass and turf"],
        [("Size", "5"), ("Stitching", "Machine"), ("Surface", "Grass, turf"), ("Bladder", "Butyl")]),
    "Badminton Racket": ("A light badminton racket with good control for beginners and club players.",
        ["Weighs only 85 g", "Head-light balance", "Cover included"],
        [("Weight", "85 g"), ("Frame", "Aluminium + steel"), ("Balance", "Head-light"), ("Grip", "G4")]),
    "Dumbbell Set": ("A dumbbell set for strength training at home.",
        ["2 x 5 kg", "Soft-grip handles", "Rubber coated"],
        [("Weight", "2 x 5 kg"), ("Material", "Rubber coated"), ("Handle", "Soft grip")]),
    "Skipping Rope": ("A fast skipping rope with an adjustable length, for cardio anywhere.",
        ["Adjustable length", "Ball-bearing handles", "Tangle-free cable"],
        [("Length", "Up to 3 m, adjustable"), ("Handles", "Foam, ball bearing"), ("Cable", "PVC-coated steel")]),
}

def product_details(brand: str, item: str) -> dict:
    """Description, highlights and specifications for one demo product (Episode 047)."""
    about, highlights, specs = ITEM_INFO[item]
    return {
        "description": f"{about}\n\nThe {brand} {item} is sold by ShopSphere with a GST invoice. "
                       "Easy 7-day returns if the product arrives damaged or is not what you ordered.",
        "highlights": highlights,
        "specifications": [{"name": "Brand", "value": brand}] + [{"name": n, "value": v} for n, v in specs],
    }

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
                    "price": price,
                    "mrp": max(mrp, price),
                    "stock": (b * 13 + i * 7) % 60,
                    "rating": Decimal((30 + (b * 3 + i * 5) % 21)) / 10,       # 3.0 – 5.0
                    "rating_count": (b * 97 + i * 53) % 900,
                    "category_slug": SUBCATEGORY.get(item, slug),
                    **product_details(brand, item),   # Episode 047: description, highlights, specs
                })
    return products

def demo_images(sku: str, name: str) -> list[dict]:
    """Two placeholder pictures per product. Real photos go to cloud storage (S3) later."""
    return [
        {"url": f"https://placehold.co/600x600/png?text={sku}", "alt_text": f"{name} - front"},
        {"url": f"https://placehold.co/600x600/png?text={sku}-2", "alt_text": f"{name} - side"},
    ]


# ---------- Episode 049: demo reviews ----------
# Demo customers who wrote the reviews. No password: nobody can log in as them.
# example.com is reserved for examples: these addresses can never belong to a real person.
REVIEWERS = [
    ("Aarav Sharma", "aarav.sharma@example.com"), ("Priya Patil", "priya.patil@example.com"),
    ("Rohan Deshmukh", "rohan.deshmukh@example.com"), ("Sneha Kulkarni", "sneha.kulkarni@example.com"),
    ("Vikram Singh", "vikram.singh@example.com"), ("Ananya Iyer", "ananya.iyer@example.com"),
    ("Karan Mehta", "karan.mehta@example.com"), ("Pooja Joshi", "pooja.joshi@example.com"),
    ("Arjun Nair", "arjun.nair@example.com"), ("Meera Reddy", "meera.reddy@example.com"),
    ("Siddharth Rao", "siddharth.rao@example.com"), ("Neha Gupta", "neha.gupta@example.com"),
]
 
REVIEW_TEXT = {
    5: [("Excellent product", "Works exactly as described. Great quality for the price and the delivery was quick."),
        ("Totally worth it", "Using it daily for a month now. No problems at all, I would buy it again."),
        ("Better than expected", "The quality is much better than I expected at this price. Highly recommended.")],
    4: [("Very good", "Good quality and does the job well. Only the packaging could have been better."),
        ("Good value for money", "Nice product for the price. One small thing could be improved, otherwise happy."),
        ("Happy with it", "Works well. Delivery took one extra day, but the product itself is good.")],
    3: [("Okay for the price", "Average product. It works, but the finish is not as good as in the photos."),
        ("It is fine", "Does what it says, nothing more. Expected a little better quality.")],
    2: [("Not great", "Started giving problems after two weeks. Expected better from this brand."),
        ("Below expectations", "The size and the quality were not what the description said.")],
    1: [("Disappointed", "Poor quality. It stopped working after a few days and I had to return it.")],
}
# Star patterns: a product with a high rating gets mostly 5s and 4s, a low one more 3s and 2s.
PATTERNS = {
    "high": [5, 5, 4, 5, 4, 5, 3, 5],
    "mid": [4, 5, 3, 4, 4, 2, 5, 4],
    "low": [3, 4, 2, 3, 5, 1, 3, 4],
}
 
 
def demo_reviews(sku: str, rating: Decimal) -> list[dict]:
    """0–8 reviews for one product. Same input → same output (no random)."""
    h = sum(ord(c) * (k + 1) for k, c in enumerate(sku))
    count = h % 9                                    # some products have NO reviews ("Be the first")
    pattern = PATTERNS["high" if rating >= Decimal("4.3") else "mid" if rating >= Decimal("3.6") else "low"]
    reviews = []
    for k in range(count):
        stars = pattern[(h + k) % len(pattern)]
        texts = REVIEW_TEXT[stars]
        title, body = texts[(h + k) % len(texts)]
        reviewer = (h + k * 5) % len(REVIEWERS)
        reviews.append({
            "reviewer": reviewer,
            "rating": stars,
            "title": title,
            "body": body,
            "is_verified_purchase": (h + k) % 4 != 0,           # 3 of 4 reviews are verified
            "days_ago": (h * 7 + k * 11) % 180 + 1,
            # who found it helpful: other reviewers, never the author
            "voters": [v for v in range(len(REVIEWERS)) if v != reviewer and (h + k + v) % 3 == 0][: (h + k) % 7],
        })
    # one review per reviewer per product (the UNIQUE rule): keep the first
    seen, unique = set(), []
    for r in reviews:
        if r["reviewer"] not in seen:
            seen.add(r["reviewer"]); unique.append(r)
    return unique