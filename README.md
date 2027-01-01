# ShopSphere — AI-Powered E-Commerce (Zero to Production)

ShopSphere is the educational, full-stack e-commerce project developed step by step in the **Nilesh Technology — AI Ecommerce: Zero to Production** series. We will implement a customer storefront, administration workflows, a Python API, PostgreSQL storage, payment integration, and AI-powered shopping features over successive episodes.

> **Current progress (Episode 050, version 0.37.0):** The FastAPI backend is complete through Phase 6: products, categories and images on PostgreSQL, JWT login with refresh tokens, roles, email verification, password reset, Google login, admin two-factor login, rate limiting and an audit log (444 tests). Phase 7 starts the React storefront: Episode 038 set up React + TypeScript + Vite + Tailwind CSS with design tokens; Episode 039 designs the storefront: wireframes, colours, type scale and the first components (see `docs/EP039_Storefront_UI_Design.md`); Episode 040 adds a typed API client: TypeScript types generated from the OpenAPI spec, React Query and one error handler; Episode 041 adds React Router, the store header (search, category mega-menu, account menu, cart badge) and the phone menu + bottom nav; Episode 042 builds the homepage hero: an auto-sliding banner carousel, a category icon strip and offer strips; Episode 043 adds the homepage sections (Deals of the Day with a countdown, Best Sellers, New Arrivals, Top Brands) from one new `GET /api/v1/home` endpoint; Episode 044 builds the reusable `ProductCard` with a wishlist heart; Episode 045 builds the product listing page: filter sidebar (price slider, brands, rating, discount, stock), sort, pagination and a mobile filter drawer, all kept in the URL, with a new `GET /api/v1/products/facets` endpoint; Episode 046 builds the product details page (part 1) at `/p/{slug}-{id}`: image gallery with hover zoom and a full-screen viewer, price block, stock badge, offers and a delivery pincode check from two new endpoints, and Add to Cart / Buy Now with a cart kept in the browser. Product photos are placeholders until admin image upload (Episode 076). Cart, orders, payments, AI and deployment come later. Episode 047 completes the product page: highlights and a specifications table (two JSON columns, one migration), the description, Similar Products (`GET /products/{id}/similar`), Recently Viewed (`GET /products/by-ids`, ids kept in the browser) and a sticky buy bar on phones. Episode 048 adds the search experience: a search box with suggestions while typing (`GET /api/v1/search/suggestions`, debounced, full keyboard support), multi-word search on name and brand, and a helpful "no results" page (`GET /api/v1/search/help`). Episode 049 adds ratings & reviews: `reviews` and `review_votes` tables (one migration, one review per customer per product, one helpful vote per person), a reviews API with sort, star filter and pages, a summary with star breakdown bars, a Verified Purchase badge, helpful votes, and demo reviews in the seed — the product rating is now the real average of its reviews. Episode 050 adds review photos: upload (JPEG/PNG/WebP, max 3 MB, max 4 per review, checked by Pillow, GPS/EXIF removed), a moderation flag (pending → approved/rejected by an admin), a "Customer photos" gallery and photos under each review.

## Technologies

| Layer       | Technology                        | Current state                                                           |
| ----------- | --------------------------------- | ----------------------------------------------------------------------- |
| Backend API | Python, FastAPI, Uvicorn          | Built in Episodes 014–037                                               |
| Frontend    | React, TypeScript, Vite, Tailwind | 038 setup • 039 design • 040 API • 041 header • 042 hero • 043 sections |
| Database    | PostgreSQL, SQLAlchemy, Alembic   | In use since Episode 018                                                |
| Payment     | Razorpay                          | Planned                                                                 |
| AI          | LLMs, embeddings, semantic search | Planned                                                                 |
| Deployment  | Docker, AWS, CI/CD                | Planned                                                                 |

## Repository layout

```text
ai-ecommerce/
├── README.md              # This project overview
├── backend/
│   ├── README.md          # Backend installation and run guide
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── .env.example
│   ├── app/               # main.py, core/, schemas/, data/, services/, routers/
│   └── tests/
├── frontend/
│   ├── README.md          # Frontend run guide, design tokens, folder structure
│   ├── package.json
│   ├── vite.config.ts
│   └── src/               # main.tsx, App.tsx, styles/, components/, pages/, ...
├── docs/                  # BRD, SRS, HLD, LLD, ERD and course notes
├── infra/                 # Future infrastructure configuration
├── .gitignore
└── .env.example
```

Some directories or files may be introduced gradually in later lessons. `backend/.venv/` is a local environment that must remain outside Git.

## Where to start

1. Clone or open the **existing** `ai-ecommerce` repository in VS Code; don't run `git init` again if it is already a Git repository.
2. For **Python/FastAPI installation, dependencies, starting the server, and testing `/health`**, read [`backend/README.md`](backend/README.md).
3. For **the React storefront (Node.js, `npm run dev`, design tokens)**, read [`frontend/README.md`](frontend/README.md).
4. Review the design artifacts in `docs/` (the storefront UI design is `docs/EP039_Storefront_UI_Design.md`) before modifying API contracts or database schemas.
5. Never commit a real `.env`, API key, payment key, credential, or `backend/.venv/`.

## Run the project

**Backend (available after Episode 014 setup):** See [`backend/README.md`](backend/README.md). Its local API will use `http://127.0.0.1:8000`, and its interactive documentation will use `http://127.0.0.1:8000/docs` when the server is running.

**Frontend (Episodes 038–043):** See [`frontend/README.md`](frontend/README.md). `npm run dev` in `frontend/` serves the storefront at `http://localhost:5173`; `/api` calls go through the Vite proxy to the backend.

## Development workflow

Use small, reviewed commits; keep secrets out of Git; update relevant documentation as implementation changes. In course videos, show actual commands and results rather than presenting unimplemented features as finished.

## Learning sequence

Requirements and architecture → repository setup → FastAPI foundation → PostgreSQL/data access → frontend → authentication → catalog/cart/orders → payments → AI features → tests → deployment.
