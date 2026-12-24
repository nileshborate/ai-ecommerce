"""Episode 043: builds the homepage data from four small queries."""
from datetime import datetime, time, timedelta, timezone
 
from sqlalchemy.orm import Session
 
from ..repositories import product_repository as repo
from ..schemas.home import BrandCount, Deals, HomeRead
from ..schemas.product import ProductRead
 
# India has no daylight saving time, so a fixed +05:30 offset is always right.
# (A fixed offset also needs no timezone database, which Windows Python does not have.)
STORE_TZ = timezone(timedelta(hours=5, minutes=30), name="IST")
ROW_SIZE = 10     # products per homepage row
BRAND_COUNT = 8   # brands in the Top Brands row
 
 
def deals_end(now: datetime) -> datetime:
    """Deals of the Day end at the next midnight in the store's time zone."""
    local = now.astimezone(STORE_TZ)
    tomorrow = local.date() + timedelta(days=1)
    return datetime.combine(tomorrow, time.min, tzinfo=STORE_TZ)

def get_home(db: Session, now: datetime | None = None) -> HomeRead:
    now = now or datetime.now(timezone.utc)
 
    def products(rows):
        return [ProductRead.model_validate(p) for p in rows]
 
    return HomeRead(
        server_time=now,
        deals=Deals(ends_at=deals_end(now), items=products(repo.top_deals(db, ROW_SIZE))),
        best_sellers=products(repo.best_sellers(db, ROW_SIZE)),
        new_arrivals=products(repo.new_arrivals(db, ROW_SIZE)),
        top_brands=[BrandCount(name=b, product_count=n) for b, n in repo.top_brands(db, BRAND_COUNT)],
    )