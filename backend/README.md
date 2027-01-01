# ShopSphere Backend — FastAPI

The `backend/` folder contains the ShopSphere Python API. Episode 014 introduces the application, a virtual environment, FastAPI installation, Uvicorn, and the first health endpoint.

## Requirements

- Windows 10/11, PowerShell, and VS Code (the course's recording environment)
- Python 3.13 recommended for this lesson, if installed
- Git (for the existing repository)
- Internet connectivity for dependency installation

The commands below assume you opened a PowerShell terminal at the **repository root** (`ai-ecommerce/`). Confirm this with `Get-Location`.

## 1. Check Python

```powershell
python --version
py -0p
py -3.13 --version
```

The Windows Python launcher may point to a different interpreter from `python`. If Python 3.13 is unavailable, choose an installed, supported Python version and adjust the venv creation command below.

## 2. Create the virtual environment

```powershell
py -3.13 -m venv .\backend\.venv
.\backend\.venv\Scripts\python.exe --version
.\backend\.venv\Scripts\python.exe -m pip --version
```

For a verified alternative Python interpreter:

```powershell
python -m venv .\backend\.venv
```

No PowerShell activation is required: we call the virtual environment's Python executable directly. Do **not** commit `.venv/` to Git.

## 3. Install backend dependencies

Ensure `backend/requirements.txt` contains:

```text
fastapi[standard]
```

Then run at the repository root:

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
.\backend\.venv\Scripts\python.exe -m pip show fastapi
.\backend\.venv\Scripts\python.exe -m pip show uvicorn
```

Versions shown on your computer are authoritative; they may differ from the course recording.

## 4. Run the API

From the repository root:

```powershell
.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Keep the terminal open. The `--reload` flag is for **local development**, not production.

| URL                                  | Purpose                                   |
| ------------------------------------ | ----------------------------------------- |
| `http://127.0.0.1:8000/health`       | Process-level health endpoint             |
| `http://127.0.0.1:8000/docs`         | Swagger UI, interactive API documentation |
| `http://127.0.0.1:8000/openapi.json` | OpenAPI schema                            |

Expected output for `GET /health`:

```json
{ "status": "ok", "service": "shopsphere-api" }
```

This **does not** check PostgreSQL connectivity or dependent services. Those integrations arrive in later episodes.

Stop the development server with **Ctrl+C**. If port 8000 is already in use, change `--port 8000` to an available port such as `8001`, and adjust the browser URLs accordingly.

## Current source files

```text
backend/
├── README.md
├── .env.example            # copy to backend/.env (never commit .env)
├── requirements.txt        # app dependencies
├── requirements-dev.txt    # test dependencies
├── migrations/             # Alembic: env.py + versions/ (one file per table change)
├── app/
│   ├── main.py             # creates the FastAPI app and includes routers
│   ├── core/config.py      # settings loaded from environment / backend/.env
│   ├── db/base.py          # DeclarativeBase + naming convention
│   ├── db/session.py       # engine, SessionLocal, get_db dependency
│   ├── models/             # ORM models: Category, Product
│   ├── schemas/            # Pydantic: ProductCreate, ProductPatch, ProductRead, CategoryRead
│   ├── repositories/       # database queries only (select, get, add, delete)
│   ├── services/           # business rules (404, 409, valid category) + transactions
│   └── routers/
│       ├── system.py       # GET /health, GET /health/db, GET /about
│       ├── categories.py   # GET /categories
│       └── products.py     # /products CRUD (PostgreSQL)
└── tests/
    ├── conftest.py         # shared SQLite test database + client fixtures
    ├── test_main.py        # system endpoints
    ├── test_categories.py
    ├── test_products.py    # product CRUD on a real (SQLite) database
    └── test_migrations.py
```

Each layer has one job: **routers** handle HTTP, **services** hold business rules and transactions, **repositories** talk to the database, **schemas** validate data, **models** describe tables, and **core** holds configuration.

## Troubleshooting

- **`py -3.13` not found:** run `py -0p`; select an installed interpreter and re-create the venv using its path.
- **`ModuleNotFoundError: fastapi`:** run `pip install` through `backend/.venv/Scripts/python.exe`, not a different/global Python installation.
- **`Error loading ASGI app`:** verify `backend/app/main.py` exists, exports `app`, and run the documented Uvicorn command from the repository root.
- **Port in use:** use a different `--port`, then update your browser address.
- **PowerShell activation restricted:** direct execution of `.venv/Scripts/python.exe` avoids the activation script.
- **Dependency installation fails:** check internet/network, read the actual error, and retry only after correcting the cause.

## Future work

PostgreSQL, SQLAlchemy models, Alembic migrations, authentication and authorization, product/cart/order APIs, payments, integration testing, AI features, and production configuration.

## Episode 015 — FastAPI GET APIs, Parameters & Testing

### Install application dependencies (from repository root)

.\backend\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt

### Install development/test dependencies (from repository root)

.\backend\.venv\Scripts\python.exe -m pip install -r .\backend\requirements-dev.txt

### Start API (from repository root)

.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000

### Test API (separate terminal)

.\backend\.venv\Scripts\python.exe -m pytest -v backend/tests

### API endpoints

- GET /health: application status
- GET /about: project name and version
- GET /products: product catalog page; filters, sort and pagination (Episode 023)
- GET /products/{product_id}: one product; HTTP 404 if missing, HTTP 422 if path input invalid
- /docs: interactive OpenAPI (Swagger UI)

(Episodes 015–020 used an in-memory list; since Episode 021 products are stored in PostgreSQL.)

## Episode 016 — POST, PUT, PATCH & DELETE

- POST /products: create a product (201), duplicate SKU returns 409
- PUT /products/{product_id}: replace all editable fields
- PATCH /products/{product_id}: partial update (empty body or null value returns 422)
- DELETE /products/{product_id}: remove a product (204 No Content)

## Episode 017 — Project structure, configuration & .gitignore fix

### Configure environment (first time only, from repository root)

```powershell
Copy-Item .\backend\.env.example .\backend\.env
```

Edit `backend/.env` if needed. The real `.env` file is ignored by Git.

### Install / update dependencies

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt -r .\backend\requirements-dev.txt
```

`pydantic-settings` is new in this episode.

### Run and test (unchanged commands)

```powershell
.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
.\backend\.venv\Scripts\python.exe -m pytest -q backend/tests
```

All endpoints behave exactly as in Episode 016. `GET /about` now also returns `environment`.

### Git: never commit cache files

Python creates `__pycache__/` folders and `.pyc` files automatically. `.gitignore` excludes them; files that were already committed must be removed from Git tracking once with `git rm -r --cached` (the files stay on your disk).

## Episode 018 — PostgreSQL setup & database connection

1. Install PostgreSQL (with pgAdmin) and keep the `postgres` password safe.
2. Create the application user and database (pgAdmin Query Tool or SQL Shell):

```sql
CREATE USER shopsphere_user WITH PASSWORD 'shopsphere_dev_123';
CREATE DATABASE shopsphere OWNER shopsphere_user;
```

3. Add the connection string to `backend/.env` (never commit this file):

```text
DATABASE_URL=postgresql+psycopg://shopsphere_user:shopsphere_dev_123@localhost:5432/shopsphere
```

Format: `postgresql+psycopg://USER:PASSWORD@HOST:PORT/DATABASE`. If the password contains `@`, `:` or `/`, URL-encode it.

4. Install the new dependencies (`sqlalchemy`, `psycopg[binary]`) and run the API:

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
```

5. Open `GET /health/db`: **200** with the PostgreSQL version when connected, **503** "Database is not reachable" when PostgreSQL is stopped.

Products are still stored in memory; tables and migrations come next.

## Episode 019 — SQLAlchemy ORM models & real tables

Decision: one SKU per product for the MVP (variants later).

| Table      | Key rules                                                                                                                                  |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| categories | id PK, name UNIQUE, slug UNIQUE, created_at                                                                                                |
| products   | id PK, sku UNIQUE, price NUMERIC(10,2) CHECK > 0, stock CHECK >= 0, category_id FK → categories ON DELETE RESTRICT, created_at, updated_at |

Create the tables once (temporary — replaced by Alembic migrations in Episode 020; `create_tables.py` is removed there):

```powershell
.\backend\.venv\Scripts\python.exe -m backend.app.db.create_tables
```

`GET /categories` is the first endpoint that reads real rows from PostgreSQL. Products API still uses the in-memory list until Episode 021.

Tests use an in-memory SQLite database through `app.dependency_overrides`, so they run without PostgreSQL.

## Episode 020 — Alembic database migrations

From now on, **every table change is a migration**. Never create or change tables by hand in pgAdmin, and do not use `create_all` on a real database.

| File                            | Purpose                                                                             |
| ------------------------------- | ----------------------------------------------------------------------------------- |
| `alembic.ini` (repository root) | Alembic settings. No database URL here — it would expose the password.              |
| `backend/migrations/env.py`     | Reads `DATABASE_URL` from `backend/.env` and uses `Base.metadata` for autogenerate. |
| `backend/migrations/versions/`  | One Python file per change, committed to Git.                                       |

`Base` now has a naming convention, so every primary key, unique key, foreign key and index gets a predictable name (for example `uq_products_sku`).

### Commands (run from the repository root, venv active)

```powershell
pip install -r .\backend\requirements.txt          # installs alembic
alembic revision --autogenerate -m "describe the change"
alembic upgrade head          # apply all pending migrations
alembic downgrade -1          # undo the last migration
alembic current               # revision the database is on
alembic history               # all migrations, oldest at the bottom
alembic check                 # models and database are in sync?
```

Always open and review a generated migration before running `upgrade`. Autogenerate does not detect everything (for example a renamed column looks like drop + add).

### Migrations in this episode

1. `create categories and products` — both tables with all constraints and the `ix_products_category_id` index.
2. `add brand to products` — `brand VARCHAR(80) NULL`. Nullable, so existing rows stay valid.

### Existing databases from Episode 019

Tables made by `create_all` have no migration history. On a development database with demo data only, drop `products` and `categories` once, then run `alembic upgrade head`. (On a database with real data you would use `alembic stamp head` instead.)

Tests: `test_migrations.py` checks there is a single head and runs upgrade → downgrade on a temporary SQLite file. 31 tests.

## Episode 021 — Product CRUD on PostgreSQL

The `/products` API now reads and writes the `products` table. The in-memory `data/product_store.py` is removed.

| Layer      | File                                 | Job                                                                                   |
| ---------- | ------------------------------------ | ------------------------------------------------------------------------------------- |
| Router     | `routers/products.py`                | HTTP: path/query/body, status codes, `Depends(get_db)`                                |
| Service    | `services/product_service.py`        | Rules: 404, 409 duplicate SKU, 422 unknown category, `commit` / `rollback`            |
| Repository | `repositories/product_repository.py` | Queries: `db.get`, `select(...)`, `add`, `delete`                                     |
| Schemas    | `schemas/product.py`                 | `ProductCreate`, `ProductPatch`, `ProductRead` (nested category, computed `in_stock`) |

### API contract changes (version 0.8.0)

- Create/replace body: `sku, name, description?, brand?, price, stock, is_active, category_id`.
- Responses include `category {id, name, slug}`, `in_stock` (stock > 0), `created_at`, `updated_at`.
- `price` is a decimal string, for example `"799.00"` (exact money, never float).
- `GET /products?category=electronics` filters by category **slug**.
- Unknown `category_id` → **422** `Category does not exist`. Duplicate SKU → **409**.

### Transactions

`db.commit()` saves, `db.refresh()` reloads values written by PostgreSQL (id, timestamps), and `db.rollback()` undoes a failed transaction. If the UNIQUE constraint rejects a SKU (two requests at the same moment), the service rolls back and returns 409.

### Tests

`tests/conftest.py` shares the SQLite test database. `test_products.py` covers every CRUD path, including the rollback. 32 tests.

## Episode 022 — MRP, discount & rating

New product fields (version 0.9.0):

| Field          | Type                     | Rule                                                                                                                      |
| -------------- | ------------------------ | ------------------------------------------------------------------------------------------------------------------------- |
| `mrp`          | Numeric(10, 2), NOT NULL | Maximum Retail Price. `mrp >= price` (Pydantic + CHECK `ck_products_mrp_gte_price`). Empty in POST/PUT → same as `price`. |
| `rating`       | Numeric(2, 1), default 0 | 0.0 – 5.0 (Pydantic `ge=0, le=5` + CHECK `ck_products_rating_range`)                                                      |
| `rating_count` | Integer, default 0       | `>= 0` (CHECK `ck_products_rating_count_not_negative`)                                                                    |

Calculated in `ProductRead` (never stored): `discount_percent` = round((mrp − price) / mrp × 100) and `savings` = mrp − price.

### Migration `add mrp and rating to products` (edited by hand)

Autogenerate wrote `add_column('mrp', nullable=False)`, which fails on a table with rows (`column "mrp" contains null values`), and it does not detect CHECK constraints. The final migration:

1. adds `mrp` as nullable (`rating` and `rating_count` use `server_default="0"`),
2. runs `UPDATE products SET mrp = price` for existing rows,
3. makes `mrp` NOT NULL and creates the three CHECK constraints.

`op.batch_alter_table` makes the same migration work on PostgreSQL and on SQLite (tests). 40 tests, including a test that the migration fills `mrp` for old rows.

## Episode 023 — Pagination, sorting, filters & indexes

`GET /products` now returns **one page** plus the numbers a store UI needs (version 0.10.0):

```json
{ "items": [ ... ], "total": 3043, "page": 1, "size": 12, "pages": 254 }
```

| Query parameter          | Example          | Rule                                                                    |
| ------------------------ | ---------------- | ----------------------------------------------------------------------- |
| `page`, `size`           | `page=2&size=12` | page ≥ 1, size 1–50 (default 12)                                        |
| `category`               | `electronics`    | category slug                                                           |
| `brand`                  | `logitech`       | case-insensitive                                                        |
| `min_price`, `max_price` | `500`, `2000`    | `min_price` ≤ `max_price`, else 422                                     |
| `min_rating`             | `4`              | 0–5                                                                     |
| `in_stock`               | `true`           | stock > 0                                                               |
| `q`                      | `mouse`          | name contains (ILIKE), 2–50 characters                                  |
| `sort`                   | `price_asc`      | `newest`, `price_asc`, `price_desc`, `rating`, `popularity`, `discount` |

- The filters are one Pydantic model (`ProductFilters`) used with `Annotated[ProductFilters, Query()]`.
- `schemas/common.py` has a generic `Page[T]`, reused later for orders and reviews.
- Only active products (`is_active = true`) are listed.
- Every sort ends with `id`, so rows with the same price never move between pages.
- `total` uses `SELECT count(*)` on the same filtered query.

### Indexes

Migration `add product indexes` adds `ix_products_price`, `ix_products_rating` and `ix_products_created_at` (`index=True` in the model). With 10,000 demo rows, `EXPLAIN` changes from `Seq Scan + Sort` to `Index Scan using ix_products_price`.

Demo rows for practice (pgAdmin), removed again in Episode 024:

```sql
-- delete later with: DELETE FROM products WHERE sku LIKE 'GEN-%';
INSERT INTO products (sku, name, brand, price, mrp, stock, rating, rating_count, category_id)
SELECT 'GEN-' || g, 'Demo product ' || g,
       (ARRAY['Logitech', 'HP', 'Dell', 'Classmate', 'Cello', 'Boat'])[1 + g % 6],
       50 + (g * 37) % 4950, round((50 + (g * 37) % 4950) * (1 + (g % 5) * 0.1), 2),
       g % 50, round((g % 51) / 10.0, 1), g % 500, 1 + g % 2
FROM generate_series(1, 10000) AS g;
```

47 tests.

## Episode 024 — Test database & seed data

### Tests on a real PostgreSQL test database

1. pgAdmin → Query Tool: `CREATE DATABASE shopsphere_test OWNER shopsphere_user;`
2. `backend/.env`: `TEST_DATABASE_URL=postgresql+psycopg://shopsphere_user:<password>@localhost:5432/shopsphere_test`
3. `python -m pytest -v .\backend\tests\`

`tests/conftest.py`:

- builds the test database with **Alembic** (`upgrade head`), the same migrations as production;
- refuses to run if the test URL equals `DATABASE_URL` or the database name does not end with `_test`;
- empties the tables before every test with `TRUNCATE ... RESTART IDENTITY` (sequences are not rolled back by transactions, so ids start at 1 again);
- falls back to in-memory SQLite when `TEST_DATABASE_URL` is empty (quick runs, CI later).

The development database is never touched by tests.

### Seed data (version 0.11.0)

```powershell
python -m backend.app.db.seed
```

Loads 6 categories and 120 realistic products (`app/db/seed_data.py`). It is **idempotent**: categories are matched by slug and products by SKU, so a second run updates instead of duplicating. Everything runs in one transaction.

Remove the Episode 023 demo rows first (one time):

```sql
DELETE FROM products WHERE sku LIKE 'GEN-%';
```

53 tests (new: `test_seed.py`).

## Episode 025 — Product images & category tree

### Category tree (self-referencing foreign key)

`categories.parent_id` points to another row of the **same** table. `NULL` = top-level category.

- `ck_categories_not_own_parent` (CHECK): a category is never its own parent.
- The API also refuses loops: a category cannot be moved under its own child (`422`).
- `GET /products?category=electronics` includes all subcategories (Audio, Computer Accessories). The repository uses a **recursive CTE** (`WITH RECURSIVE`) to collect the ids of the whole subtree.

| Method | Path                    | Purpose                                            |
| ------ | ----------------------- | -------------------------------------------------- |
| GET    | /categories             | flat list, now with `parent_id`                    |
| GET    | /categories/tree        | nested tree, like a store menu                     |
| POST   | /categories             | create a category (optional `parent_id`)           |
| PATCH  | /categories/{id}/parent | move under another category, or `null` = top level |

### Product images (version 0.12.0)

The database stores the image **URL**, never the file bytes (files go to cloud storage, S3 in Phase 15).

- Table `product_images`: `url`, `alt_text`, `position` (display order), `is_main`.
- `ON DELETE CASCADE`: deleting a product deletes its image rows.
- Partial unique index `uq_product_images_one_main_per_product` (`WHERE is_main`): at most **one main image** per product.
- The first image becomes the main image automatically; deleting the main image promotes the next one.
- `ProductRead` now returns `images` and `main_image_url`. Images load with `selectin` (one extra query per page, no N+1).

| Method | Path                                  | Purpose                                     |
| ------ | ------------------------------------- | ------------------------------------------- |
| GET    | /products/{id}/images                 | images in display order                     |
| POST   | /products/{id}/images                 | add an image (`url`, `alt_text`, `is_main`) |
| PUT    | /products/{id}/images/{image_id}/main | make it the main image                      |
| DELETE | /products/{id}/images/{image_id}      | remove an image                             |

### Migration `category tree and product images` (edited by hand)

Autogenerate creates `product_images` and `parent_id`. Two edits:

1. the `categories` changes go inside `op.batch_alter_table("categories")` so SQLite (tests) can run them;
2. `create_check_constraint("ck_categories_not_own_parent", ...)` is added by hand: autogenerate does not detect CHECK constraints on existing tables.

```powershell
alembic upgrade head
python -m backend.app.db.seed     # 8 categories (2 subcategories), 240 demo images
```

`tests/conftest.py` now empties **every** model table (`Base.metadata.sorted_tables`), so new tables are never forgotten.

75 tests (new: `test_category_tree.py`, `test_product_images.py`).

## Episode 026 — Errors, logging, CORS & API versioning (version 0.13.0)

### API versioning

Business endpoints now live under **`/api/v1`**: `/api/v1/products`, `/api/v1/categories`, `/api/v1/products/{id}/images`.
Health checks stay at the root (`/health`, `/health/db`, `/about`) for load balancers and monitoring.
A future breaking change goes to `/api/v2` while `/api/v1` keeps working for old clients.

### One error format

Every error, whatever raised it (our services, Pydantic, an unknown URL, a bug), returns:

```json
{
  "code": "not_found",
  "message": "Product not found",
  "details": [],
  "request_id": "a1b2c3d4e5f6"
}
```

| Situation                                 | Status | `code`                                                            |
| ----------------------------------------- | ------ | ----------------------------------------------------------------- |
| Wrong / missing fields                    | 422    | `validation_error` (every field in `details`)                     |
| Business rule (MRP < price, loop in tree) | 422    | `unprocessable`                                                   |
| Not found / unknown URL                   | 404    | `not_found`                                                       |
| Duplicate SKU or slug                     | 409    | `conflict`                                                        |
| Wrong HTTP method                         | 405    | `method_not_allowed`                                              |
| Bug                                       | 500    | `internal_error` (no internal details; full traceback in the log) |

Handlers: `app/core/errors.py`.

### Request id and logging

- Every response has an `X-Request-ID` header. A safe id sent by the client is reused, otherwise a new one is generated.
- Every log line shows the request id, so all lines of one request can be found together.
- `LOG_FORMAT=text` (development) or `LOG_FORMAT=json` (production log tools); `LOG_LEVEL=INFO`.
- Access log: `GET /api/v1/products 200 15.8ms`. Tip: `uvicorn ... --no-access-log` avoids two lines per request.
- `migrations/env.py` now calls `fileConfig(..., disable_existing_loggers=False)`: otherwise running migrations (also inside pytest) switches off the app loggers.

### CORS

The React dev server (`http://localhost:5173`) may call the API from the browser. Allowed origins: `CORS_ORIGINS` in `.env` (JSON list). `X-Request-ID` is exposed to JavaScript.

```env
API_PREFIX=/api/v1
CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173"]
LOG_LEVEL=INFO
LOG_FORMAT=text
```

Tests: `TestClient(app, base_url="http://testserver/api/v1")` in `conftest.py`, so test paths stay short. 92 tests (new: `test_errors_logging.py`).

## Episode 027 — User model & password hashing (version 0.14.0)

A `users` table and safe password storage. Sign-up comes in Episode 028, login with JWT in Episode 029.

- `app/models/user.py`: email (unique, stored lower-case), full name, optional unique mobile, `password_hash`, `is_active`, `last_login_at`, timestamps. No plain password column, ever.
- `app/core/security.py`: `hash_password`, `verify_password`, `verify_and_update` with [pwdlib](https://github.com/frankie567/pwdlib). New hashes use **Argon2id**; old **bcrypt** hashes still verify and are upgraded at the next login.
- `app/services/user_service.py`: `create_user` (409 for a duplicate email or mobile) and `authenticate` (returns the user or `None`).
- `app/schemas/user.py`: `UserRead` has no password field, so the hash can never appear in a response.
- Migration: `create users table`.

```bash
pip install "pwdlib[argon2,bcrypt]"
alembic upgrade head
python -m backend.app.db.create_user --email demo@shopsphere.dev --name "Demo Customer"
```

The password is asked with `getpass`: hidden while typing and never stored in shell history.

A stored hash looks like `$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>`: algorithm, version, settings (memory 64 MB, 3 passes, 4 lanes), the random salt and the hash itself.

Tests: 106 (new: `test_users.py`).

## Episode 028 — Customer registration (version 0.15.0)

`POST /api/v1/auth/register` creates a customer account. Login with JWT comes in Episode 029.

| Case                                      | Status | Body                                  |
| ----------------------------------------- | ------ | ------------------------------------- |
| Account created                           | 201    | `UserRead` (no password, no hash)     |
| Email already registered                  | 409    | `conflict`                            |
| Mobile number already registered          | 409    | `conflict`                            |
| Bad email, mobile, name or weak password  | 422    | `validation_error` with every problem |
| Extra field such as `role` or `is_active` | 422    | `extra_forbidden`                     |

- `app/schemas/user.py`: `UserCreate` with `EmailStr`, trimmed `full_name` (2–120), optional Indian mobile (`^[6-9]\d{9}$`) and `extra="forbid"`.
- `app/core/passwords.py`: length first (8–128), a letter and a digit, not a common password, not your email or name. All problems are returned at once.
- `user_service.register` checks email and mobile uniqueness, then hashes with Argon2id.

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register -H "Content-Type: application/json" \
  -d '{"email":"priya@example.com","full_name":"Priya Sharma","mobile":"9876543210","password":"mango river 2026"}'
```

Tests: 139 (new: `test_auth_register.py`).

## Episode 029 — Login with JWT (version 0.16.0)

| Endpoint                  | What it does                                                                                                       |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `POST /api/v1/auth/login` | Form fields `username` (your email) and `password` → `{"access_token", "token_type": "bearer", "expires_in": 900}` |
| `GET /api/v1/auth/me`     | The logged-in user. Needs `Authorization: Bearer <token>`                                                          |

- `app/core/security.py`: `create_access_token` and `decode_access_token` with [PyJWT](https://pyjwt.readthedocs.io/). HS256, 15 minutes, payload `sub` (user id), `type`, `iat`, `exp`. The payload is readable by anyone, so no secrets inside.
- `app/core/deps.py`: `oauth2_scheme` (adds the Swagger **Authorize** button) and `get_current_user`, which returns 401 for a missing, invalid or expired token, or a blocked or deleted user.
- Wrong email and wrong password give the same 401 `Invalid email or password`, and an unknown email still checks a dummy hash, so response time does not reveal which emails exist.
- New settings in `.env`: `JWT_SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`. With `ENVIRONMENT=production` the app refuses to start with the default or a short secret.

```bash
pip install pyjwt
python -c "import secrets; print(secrets.token_urlsafe(48))"   # paste into JWT_SECRET_KEY in backend/.env
curl -X POST http://127.0.0.1:8000/api/v1/auth/login -d "username=priya@example.com&password=mango river 2026"
curl http://127.0.0.1:8000/api/v1/auth/me -H "Authorization: Bearer <access_token>"
```

Tests: 159 (new: `test_auth_login.py`).

## Episode 030 — Refresh tokens & logout (version 0.17.0)

| Endpoint                       | What it does                                                                                                         |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------- |
| `POST /api/v1/auth/login`      | Now returns `access_token` (15 minutes) **and** `refresh_token` (7 days)                                             |
| `POST /api/v1/auth/refresh`    | `{"refresh_token": "..."}` → a NEW access token and a NEW refresh token. The old refresh token is used up (rotation) |
| `POST /api/v1/auth/logout`     | `{"refresh_token": "..."}` → 204. This device's refresh token stops working                                          |
| `POST /api/v1/auth/logout-all` | Needs `Authorization: Bearer`. 204. Every device of this user is logged out                                          |

- `refresh_tokens` table: `user_id`, `token_hash` (SHA-256, never the raw token), `family_id`, `expires_at`, `revoked_at`.
- **Reuse detection:** if a used or logged-out refresh token comes back, the whole family (that login) is revoked and the user must log in again.
- The access token cannot be revoked: after logout it still works until it expires (max 15 minutes). That is why it is short.
- Swagger keeps the Authorize token after a page refresh (`persistAuthorization`).
- New setting: `REFRESH_TOKEN_EXPIRE_DAYS=7`. Migration: `create refresh tokens table`.

Tests: 180 (new: `test_auth_refresh.py`).

## Episode 031 — Change password & edit profile (version 0.18.0)

| Endpoint                            | What it does                                                                                                                                                                            |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `PATCH /api/v1/auth/me`             | Needs `Authorization: Bearer`. `{"full_name": "...", "mobile": "..."}`: send only what changes. `"mobile": null` removes the mobile. Any other field (`is_active`, `email`, ...) is 422 |
| `POST /api/v1/auth/change-password` | Needs `Authorization: Bearer`. `{"current_password": "...", "new_password": "..."}` → a new token pair for this device                                                                  |

- Wrong current password: **400** (not 401: the token is fine).
- After a password change: every refresh token is revoked, and access tokens issued before the change get 401 `Password changed, please log in again` at once.
- New column `users.password_changed_at`. Migration: `add password changed at to users`.
- Fixed from Episode 030: the leaked JWT key was rotated; `.env.example` has `JWT_SECRET_KEY=change-me` again, and a test checks it.

> **A secret pushed to GitHub is burned.** Deleting it in a new commit is not enough: it stays in the git history. Make a new secret, put it only in `backend/.env`, and the old one becomes useless.

Tests: 207 (new: `test_auth_account.py`).

## Episode 032 — Admin roles & protected routes (version 0.19.0)

Every user has a `role`: `customer` (default for every sign-up) or `admin`.

| Who           | Catalog reads (GET) | Catalog writes (POST / PUT / PATCH / DELETE) |
| ------------- | ------------------- | -------------------------------------------- |
| Not logged in | 200                 | **401** Not authenticated                    |
| Customer      | 200                 | **403** Admin access required                |
| Admin         | 200                 | allowed                                      |

Admin-only: products (create, replace, patch, delete), categories (create, move), product images (add, set main, delete).

Make the first admin from the terminal (repository root):

```bash
python -m backend.app.db.set_role --email priya@example.com --role admin
python -m backend.app.db.set_role --email priya@example.com --role customer
python -m backend.app.db.create_user --email admin@example.com --name "Store Admin" --admin
```

- The role is read from the database on every request, so a demoted admin is stopped at once.
- Nobody can choose a role through the API: `role` in `/auth/register` or `PATCH /auth/me` is 422.
- New column `users.role`. Migration: `add role to users`.

Tests: 230 (new: `test_admin_roles.py`).

## Episode 033 — Forgot password & reset link (version 0.20.0)

| Endpoint                            | What it does                                                                                            |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `POST /api/v1/auth/forgot-password` | `{"email": "..."}` → **202**, always the same message. A one-time link is emailed if the account exists |
| `POST /api/v1/auth/reset-password`  | `{"token": "...", "new_password": "..."}` → 200. Bad, used or expired link: **400**                     |

- The link works **once** and expires after `PASSWORD_RESET_EXPIRE_MINUTES` (30). A new request kills older links.
- Only a SHA-256 hash of the token is stored (`password_reset_tokens` table).
- After a reset: every refresh token is revoked and old access tokens get 401.
- Development: the email is printed in the server terminal (`DEV EMAIL ...`). A real email provider comes in the deployment phase.

### One version for the whole app

The version lives **only** in `backend/VERSION`. Bump it once per episode (repository root):

```bash
python -m backend.app.core.version bump          # 0.19.0 -> 0.20.0
python -m backend.app.core.version bump patch    # 0.20.0 -> 0.20.1
python -m backend.app.core.version               # print the current version
```

`APP_VERSION` is no longer read from `.env`.

Tests: 252 (new: `test_password_reset.py`, `test_version.py`; `test_migrations.py` restored).

## Episode 034 — Email verification (version 0.21.0)

| Endpoint                                | What it does                                                                                           |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| `POST /api/v1/auth/register`            | Now also emails a verification link (`DEV EMAIL` in the terminal)                                      |
| `POST /api/v1/auth/verify-email`        | `{"token": "..."}` → 200 with the user, `email_verified_at` filled. Bad, used or expired link: **400** |
| `POST /api/v1/auth/resend-verification` | Needs `Authorization: Bearer`. New link, older links die → **202**                                     |

- New column `users.email_verified_at` (`null` = not verified). Accounts that existed before this episode count as verified (set in the migration).
- New table `email_verification_tokens`: SHA-256 hash only, **24 hours**, one use. Separate from the reset links, so one can never be used as the other.
- Unverified customers can still log in and browse. `require_verified_email` (403) will protect checkout later.
- A successful password reset also verifies the email. Accounts made with `create_user.py` are verified.

Tests: 268 (new: `test_email_verification.py`).

## Episode 035 — Login with Google (version 0.22.0)

| Endpoint                            | What it does                                                                                                                                                                         |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `POST /api/v1/auth/google`          | `{"id_token": "..."}` from Google's login button → **200** with our access + refresh token. Fake, expired or wrong-app token: **400**. Not configured or Google unreachable: **503** |
| `GET /api/v1/auth/google/test-page` | Development only: a page with Google's button (until the React storefront exists)                                                                                                    |

- Setup: Google Cloud Console → APIs & Services → Credentials → OAuth client ID (Web application). Authorized JavaScript origins: `http://localhost` and `http://localhost:8000`. Put the Client ID in `backend/.env` as `GOOGLE_CLIENT_ID`. No client secret is needed.
- The backend checks the token with Google's public keys: signature, audience (our Client ID), issuer and expiry (`google-auth`).
- New table `oauth_accounts`: provider + Google's stable id (`sub`). Never a Google token or password.
- Known Google account → log in. Same email as an existing account (and verified by Google) → linked. New email → new customer, already verified, **no password** (`users.password_hash` may now be NULL; use forgot password to set one).

Tests: 285 (new: `test_google_login.py`, a fake Google verifier — no internet needed).

## Episode 036 — Admin two-factor login (TOTP) (version 0.23.0)

| Endpoint                                   | What it does                                                                                         |
| ------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| `POST /api/v1/auth/2fa/setup`              | Logged in → a new secret + `otpauth://` URI. Not active yet                                          |
| `GET /api/v1/auth/2fa/qr`                  | The QR code (PNG) of the setup in progress: scan it with Google/Microsoft Authenticator              |
| `POST /api/v1/auth/2fa/enable`             | `{"code": "123456"}` → two-factor login ON, other devices logged out, **10 backup codes shown once** |
| `POST /api/v1/auth/login` / `/auth/google` | With 2FA on: `{"two_factor_required": true, "challenge_token": ...}` instead of tokens               |
| `POST /api/v1/auth/2fa/verify`             | `{"challenge_token": ..., "code": "123456"}` (or a backup code) → access + refresh token             |

- Admins must turn it on: without it every admin endpoint answers **403** (`ADMIN_2FA_REQUIRED=true`).
- TOTP (RFC 6238): phone and server share one secret; the code = HMAC(secret, 30-second window). One window before/after is accepted, a used window never again (no replay).
- The TOTP secret is **encrypted** (Fernet, `TOTP_ENCRYPTION_KEY`), because the server must read it. Backup codes are **hashed** (SHA-256), like passwords.
- Swagger: the Authorize dialog now also has **HTTPBearer**: paste the access token from `/2fa/verify`.

Tests: 308 (new: `test_two_factor.py`).

## Episode 037 — Security hardening (version 0.24.0)

| Rule                                           | What happens                                                                       |
| ---------------------------------------------- | ---------------------------------------------------------------------------------- |
| Request body > 1 MB (`MAX_REQUEST_BODY_BYTES`) | **413** `payload_too_large`, before the body is read (also without Content-Length) |
| Product `description` > 5000 characters        | **422** (every text field has a maximum)                                           |
| Login password > 128 or email > 254 characters | **401**, never hashed                                                              |
| 5 wrong passwords for one email in 15 minutes  | **429** `Retry-After` — even the right password waits                              |
| 20 failed logins from one IP in 15 minutes     | **429** for every email from that IP                                               |
| 5 wrong codes at `/2fa/verify`                 | **429** for that user                                                              |

- Rate limits live in memory (`core/rate_limit.py`): per server process, reset on restart. With several servers they move to Redis.
- New table `audit_logs`: who (`actor_id`), what (`action`, `entity_type`, `entity_id`, `changes` old → new), when (`created_at`), from where (`ip_address`, `request_id`).
- Logged: `product.created/updated/deleted`, `login.succeeded/failed/blocked`, `login.code_failed`, `2fa.enabled`, `password.changed`.
- Saved in the **same transaction** as the change. Fields named like password/token/secret/code/hash are always `[hidden]`.
- `GET /api/v1/audit-logs` (admins): filter by `entity_type`, `entity_id`, `actor_id`, `action`. Read-only.

Tests: 326 (new: `test_security_hardening.py`).

Return to the [project overview](../README.md).

## Episode 043 — Homepage API (version 0.30.0)

`GET /api/v1/home` returns everything the storefront homepage needs in **one** request
(`routers/home.py` → `services/home_service.py` → four small queries in `product_repository.py`).

| Field           | What                                       | Query                                                                            |
| --------------- | ------------------------------------------ | -------------------------------------------------------------------------------- |
| `server_time`   | the server's clock                         | lets the browser correct a wrong computer clock                                  |
| `deals.ends_at` | next midnight, India time (+05:30, no DST) | the countdown's END comes from the server                                        |
| `deals.items`   | 10 biggest discounts, in stock             | `ORDER BY (mrp - price) / mrp DESC`                                              |
| `best_sellers`  | 10 most reviewed, in stock                 | `ORDER BY rating_count DESC` (orders later: `SUM(quantity) GROUP BY product_id`) |
| `new_arrivals`  | 10 newest, in stock                        | `ORDER BY created_at DESC`                                                       |
| `top_brands`    | 8 brands with most products                | `GROUP BY brand ORDER BY COUNT(*) DESC, brand`                                   |

Tests: `tests/test_home.py` (8 tests, 334 in total).

## Episode 045 — Listing page filters (version 0.32.0)

(Episode 044 was frontend-only; `backend/VERSION` was not bumped there, so this episode bumps twice: 0.30.0 → 0.32.0.)

`GET /api/v1/products` gets two filters:

| Query                    | Meaning                                | SQL                                             |
| ------------------------ | -------------------------------------- | ----------------------------------------------- |
| `brand=Boat&brand=Sony`  | any of these brands (case-insensitive) | `lower(brand) IN ('boat', 'sony')`              |
| `min_discount=25` (0–95) | 25% off or more                        | `(mrp - price) * 100 >= 25 * mrp` (no division) |

New `GET /api/v1/products/facets` (same filters) — what the filter sidebar shows:

```json
{
  "brands": [{ "name": "Boat", "product_count": 4 }],
  "min_price": "1198.99",
  "max_price": "2068.99"
}
```

- Brand counts ignore the brand filter (ticking one brand must not hide the others).
- The price range ignores the price filter (or the slider could never widen again).
- The route is declared before `/{product_id}`: routes are matched top to bottom.

Tests: `tests/test_listing.py` (11 tests, 345 in total).

## Episode 046 — Product details page (version 0.33.0)

- `ProductRead` gets a computed `slug` ("Levi's Denim Jeans" → `levis-denim-jeans`). Not stored: the
  store URL is `/p/{slug}-{id}` and only the id is used to load the product.
- New router `routers/product_page.py` (rules in `services/product_page_service.py`):

| Endpoint                                            | Answer                                                                         |
| --------------------------------------------------- | ------------------------------------------------------------------------------ |
| `GET /api/v1/products/{id}/offers`                  | bank offer (10%, max ₹1,000, from ₹1,000), no cost EMI (from ₹3,000), delivery |
| `GET /api/v1/products/{id}/delivery?pincode=411039` | deliverable, city, days, `delivery_date`, fee, cash on delivery, message       |

- Pincode: 6 digits, not starting with 0 (`422` otherwise) — checked again on the server, because
  anyone can call the API without our page. `9xxxxx` (Army Post Office) and out-of-stock products are
  not deliverable. Pune 1 day, Mumbai 2, rest of Maharashtra/Gujarat 3, rest of India 5; Sundays are
  skipped. Free delivery from ₹499, else ₹40. Cash on delivery up to ₹10,000.
- "Today" is India time (UTC+05:30) and lives in `today()`, so tests can use a fixed date.
- These are simple rules for now; Episode 125 adds a real `serviceable_pincodes` table.

Tests: `tests/test_product_page.py` (22 tests, 367 in total).

## Episode 047 — Product details page, part 2 (version 0.34.0)

- Two new columns on `products` (migration `product highlights and specifications`):
  `highlights` (list of short texts, max 8) and `specifications` (list of `{"name", "value"}`, max 40,
  names unique). JSONB on PostgreSQL, plain JSON on SQLite (the migration tests). A LIST, not one JSON
  object: JSONB sorts object keys, a list keeps the admin's order. Episode 115 moves specifications into
  a `product_specs` table with filters.
- `python -m backend.app.db.seed` fills description, highlights and specifications for the demo products.

| Endpoint                                    | Answer                                                                                    |
| ------------------------------------------- | ----------------------------------------------------------------------------------------- |
| `GET /api/v1/products/{id}/similar?limit=8` | same category, active, in stock, closest price first, never itself (1–12)                 |
| `GET /api/v1/products/by-ids?ids=12&ids=7`  | those products in the order asked; unknown/hidden ids skipped, repeats removed (1–20 ids) |

Tests: `tests/test_product_page_part2.py` (19 tests, 386 in total).

## Episode 048 — Search experience (version 0.35.0)

- Search now needs EVERY word, in the name OR the brand: `?q=samsung earbuds` finds "Samsung Bluetooth
  Earbuds". `%` and `_` in the text are escaped, so they are searched as normal characters (not LIKE wildcards).
- New files: `schemas/search.py`, `repositories/search_repository.py`, `services/search_service.py`,
  `routers/search.py`. No migration.

| Endpoint                                       | Answer                                                                                                     |
| ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `GET /api/v1/search/suggestions?q=sam&limit=5` | up to `limit` (1–10) small products (names starting with the text first), 3 categories, 3 brands; `q` 2–50 |
| `GET /api/v1/search/help`                      | popular categories (with product counts) + 8 best sellers, for the "no results" page                       |

Typo tolerance ("did you mean"), synonyms and ranking come with the full-text search engine (EP152–153).

Tests: `tests/test_search.py` (14 tests, 400 in total).

## Episode 049 — Ratings & reviews (version 0.36.0)

- New tables (one migration): `reviews` (UNIQUE product_id + user_id: one review per customer per product,
  rating 1–5 checked by the database) and `review_votes` (primary key review_id + user_id: one helpful vote
  per person).
- `products.rating` / `rating_count` are now a COPY of the reviews: recalculated in the same transaction as every
  new, edited or deleted review (rounded to one decimal).
- `is_verified_purchase`: set by checkout once orders exist (Episode 059); today only the demo reviews have it.
- Seed: 12 demo reviewers (`@example.com`, no password: nobody can log in as them), 481 reviews and 1185 helpful
  votes, only on the demo products. Run `python -m backend.app.db.seed` after `alembic upgrade head`.

| Endpoint                                                      | Who            | Answer                                                       |
| ------------------------------------------------------------- | -------------- | ------------------------------------------------------------ |
| `GET /api/v1/products/{id}/reviews?sort=&rating=&page=&size=` | everyone       | one page of reviews (sort: recent, helpful, highest, lowest) |
| `GET /api/v1/products/{id}/reviews/summary`                   | everyone       | average, count, 5 star rows (5 → 1)                          |
| `POST /api/v1/products/{id}/reviews`                          | logged in      | 201; 409 if you already reviewed it                          |
| `PATCH /api/v1/reviews/{id}`                                  | the author     | changed review                                               |
| `DELETE /api/v1/reviews/{id}`                                 | author / admin | 204                                                          |
| `PUT /api/v1/reviews/{id}/helpful`                            | logged in      | vote (safe to repeat); not for your own review (403)         |
| `DELETE /api/v1/reviews/{id}/helpful`                         | logged in      | take the vote back                                           |

Tests: `tests/test_reviews.py` (25 tests) + one seed test, 426 in total.

## Episode 050 — Review photos (version 0.37.0)

- New table `review_photos` (one migration) with a moderation flag: `status` = pending → approved / rejected.
  Only approved photos are ever sent to shoppers.
- Upload checks (`core/images.py`): the BYTES are opened with Pillow — not the file name, not the Content-Type.
  JPEG, PNG and WebP only (no GIF, no SVG), max 3 MB, max 40 megapixels, max 4 photos per review (rejected ones
  do not count). The picture is saved again WITHOUT EXIF metadata (camera, GPS location).
- Files get a random name (`reviews/<32 hex>.jpg`) and are saved by `core/storage.py` (`LocalStorage`: save, delete,
  url) in `backend/media/` (git-ignored), served at `/media/...`. Episode 178 swaps the class for S3.
- The body limit stays 1 MB for every endpoint; only `POST /api/v1/reviews/{id}/photos` allows 4 MB.
- Deleting a photo or a review also deletes the files.

| Endpoint                                  | Who            | Answer                                                     |
| ----------------------------------------- | -------------- | ---------------------------------------------------------- |
| `POST /api/v1/reviews/{id}/photos`        | the author     | 201 (pending); 413 too big, 415 not an image, 409 too many |
| `DELETE /api/v1/review-photos/{id}`       | author / admin | 204, file deleted                                          |
| `GET /api/v1/products/{id}/review-photos` | everyone       | approved photos, newest first (max 24)                     |
| `GET /api/v1/admin/review-photos?status=` | admin          | the moderation queue (pending first)                       |
| `PATCH /api/v1/admin/review-photos/{id}`  | admin          | `{"status": "approved"}` or `"rejected"`                   |

Tests: `tests/test_review_photos.py` (18 tests), 444 in total.
