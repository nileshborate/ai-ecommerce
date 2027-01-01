# ShopSphere Frontend — React + TypeScript + Vite + Tailwind CSS

The customer storefront of ShopSphere (Phase 7 of the series). Set up in **Episode 038**; UI design in **Episode 039**; typed API client in **Episode 040**; header, navigation and routing in **Episode 041**.

## Requirements

- Node.js **22.12+** (or 20.19+) and npm — check with `node --version`
- The FastAPI backend running on port 8000 (see `../backend/README.md`)

## Run

From `ai-ecommerce/frontend/`:

```powershell
npm install        # first time, and after package.json changes
npm run dev        # http://localhost:5173
```

| Command             | What it does                                                                        |
| ------------------- | ----------------------------------------------------------------------------------- |
| `npm run dev`       | development server with instant reload                                              |
| `npm run typecheck` | TypeScript checks every file (`tsc -b`)                                             |
| `npm run lint`      | oxlint: common bugs and React hook rules                                            |
| `npm run build`     | type check + production files in `dist/`                                            |
| `npm run preview`   | serves `dist/` locally to try the build                                             |
| `npm run api:types` | regenerates `src/api/schema.d.ts` from FastAPI's `/openapi.json` (backend must run) |

## How the browser reaches the API

In development the app calls `/api/v1/...` on its own origin (port 5173), and the
Vite proxy forwards it to FastAPI on port 8000 (`vite.config.ts`). Same origin: no
CORS needed. `VITE_API_ORIGIN` (see `.env.example`) can point to another server.

> Everything that starts with `VITE_` ends up in the browser bundle. **Never put a secret there.**

## Typed API client (Episode 040)

```text
FastAPI /openapi.json ──npm run api:types──> src/api/schema.d.ts   (generated, never edit)
                                                   │
src/api/client.ts   openapi-fetch client: paths, params and answers are typed
src/api/errors.ts   ApiError + friendlyMessage(): one error format for every call
src/api/queries.ts  React Query hooks: useProducts, useProduct, useCategories
src/api/queryClient.ts  cache rules: 30 s fresh, retry only 5xx / network errors
```

- Change an endpoint in the backend → run `npm run api:types` → TypeScript shows every place to fix.
- The generator runs with `npx` (it needs TypeScript 5; our app uses TypeScript 7).
- Every failed call becomes an `ApiError` (`status`, `code`, `message`, `details`, `requestId`);
  `<ErrorMessage>` shows the friendly text, a "Try again" button and the error reference.
- React Query Devtools (the flower button, bottom left) shows the cache in development.

## Routes and layout (Episode 041)

React Router (`src/router.tsx`) maps every URL to a page. `AppLayout` draws the header and the
phone bottom nav once; only the `<Outlet />` changes, so menus and the cart count never reload.

| URL                              | Page                                                                                                       | Built fully in         |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------- | ---------------------- |
| `/`                              | homepage: hero carousel, category strip, offers (042); deals, best sellers, new arrivals, top brands (043) | 042–043                |
| `/categories`                    | all categories (phone "Categories" tab)                                                                    | 041                    |
| `/c/:slug`                       | one category, e.g. `/c/electronics`                                                                        | 045                    |
| `/search?q=…`, `/search?brand=…` | search results (brand: from Top Brands)                                                                    | 048                    |
| `/p/:id`                         | product details (placeholder)                                                                              | 046–047                |
| `/cart`, `/account`              | placeholders                                                                                               | cart episodes, 052–053 |
| `/design`                        | design system + wireframes                                                                                 | 039                    |
| `/dev`                           | the old setup-check page (API status, Add to Cart test)                                                    | 038–042                |
| anything else                    | 404 page                                                                                                   | 041                    |

Header: logo, a real search `<form>` (min. 2 characters), "All categories" mega-menu from
`/api/v1/categories/tree`, account menu, cart link with badge. Phones: hamburger menu
(categories) and a bottom nav (Home, Categories, Account, Cart). The cart count lives in
`features/cart` (`useCart()`), so every component reads the same number (Episode 046: kept in `localStorage`).

## Homepage hero (Episode 042)

`src/pages/HomePage.tsx` = `HeroCarousel` + `CategoryStrip` + `OfferStrip` (all in `src/components/home/`).

- **HeroCarousel**: the banners are plain data in `src/features/home/banners.ts`. All slides sit in one
  row that moves with `translateX(-index × 100%)`. Auto-slides every 5 s (`hooks/useInterval.ts`);
  pauses on hover, on keyboard focus, with the Pause button, and when the OS asks for reduced motion
  (`hooks/useReducedMotion.ts`). Arrows (laptop), dots, ← → keys and finger swipe (phone).
  Hidden slides are `inert`, so Tab never lands on an invisible link.
- **CategoryStrip**: round icons from `/api/v1/categories/tree` (same cache as the mega-menu).
  The slug → icon map is in `src/features/home/categoryIcons.tsx`; unknown slugs get a box icon.
- **OfferStrip**: four sample promises (free delivery, bank discount, returns, cash on delivery).

## Homepage sections (Episode 043)

`HomeSections` (`src/components/home/`) loads everything below the hero with ONE request,
`GET /api/v1/home` (`useHome()` in `src/api/queries.ts`, fresh for 1 minute).

- **Deals of the Day**: biggest discounts first, with a `Countdown`. The END time and the server's
  clock come from the backend; `hooks/useCountdown.ts` corrects a wrong computer clock
  (`offset = server_time − time the answer arrived`). At midnight the data is fetched again.
- **Best Sellers** (most reviewed for now; real order counts after checkout), **New Arrivals**.
- Each row is a `ProductRail`: scroll-snap row, arrow buttons call `scrollBy` (laptop only).
- **Top Brands**: `BrandStrip`, initials + colour from the name, links to `/search?brand=…`.

## Product card (Episode 044)

`ProductCard` (`src/components/product/`) is the ONE card used by the homepage rows,
`/c/:slug` and `/search` (through `ProductGrid`: 2 / 3 / 4 columns). Change it once, every page follows.

- Image: lazy loaded, grey "No image" box when missing or broken, the second photo fades in on hover.
- Brand, name (2 lines max: `line-clamp-2`), rating or "No reviews yet", `Price` (MRP crossed out, % off).
  `mt-auto` keeps every price on the same line in a row.
- Badges: "Out of stock" (image greyed), "Only 3 left" (stock ≤ 5), "40% off" on Deals of the Day.
- **Stretched link**: the title is the `Link`; its `::after` covers the whole card, so the card is
  clickable without putting a button inside an `<a>`. The `WishlistButton` sits above it (`z-10`) and is
  last in the HTML, so Tab reaches the name first, then the heart.
- Effects: lift + shadow on hover (laptops), small press on tap (`active:scale-[0.98]`), focus ring
  around the whole card (`has-[a:focus-visible]`), no movement with reduced motion.
- **Wishlist** (`src/features/wishlist/useWishlist.ts`): product ids in `localStorage`, shared through
  `useSyncExternalStore`; the header heart (`WishlistLink`) shows the count; other tabs stay in sync.
  Episode 051 moves it to the server; components keep calling `useWishlist()`.
- `ProductCardSkeleton` has the same size, so nothing jumps while loading. `/design` shows every card state.

## Listing page (Episode 045)

`/c/:slug` and `/search` both render `ProductListing` (`src/components/listing/`) — only the title and
the base query (`{ category }` or `{ q }`) differ.

- **Filters live in the URL**: `?brand=Boat&brand=Sony&min_price=500&min_rating=4&min_discount=25&in_stock=true&sort=price_asc&page=2`.
  Reload, Back and shared links show the same list. `src/features/listing/listingFilters.ts` converts
  URL ↔ filters (bad values are ignored); `useListingFilters()` reads and changes them. Every filter
  change goes back to page 1.
- **Sidebar** (`FilterSidebar`): two-thumb price slider (commits when you let go, not on every pixel),
  brand checkboxes with counts (+ N more), rating and discount radios ("Any" first), hide out of stock,
  Clear all. Counts and the price range come from `GET /api/v1/products/facets` (`useProductFacets`).
- **Sort bar**: "Showing 13–24 of 37 products" + a native `<select>`; **chips** show the active filters
  (× removes one); **pagination**: 1 … 4 5 6 … 10, `aria-current="page"`, scrolls back to the top.
- **Phones**: a Filters button opens the same sidebar in a native `<dialog>` drawer (Escape, focus trap
  for free; backdrop click closes; the page behind does not scroll).
- The previous page stays on screen (faded) while the next one loads (`keepPreviousData`).
- Product photos are grey placeholders (placehold.co) until admin image upload in Episode 076.

## Product page (Episode 046)

`/p/:slugId`, e.g. `/p/boat-airdopes-141-12` (`src/pages/ProductPage.tsx`, parts in `src/components/product-page/`).

- **URL**: the words (`slug`, sent by the API) are for people and search engines; only the id at the end
  loads the product (`src/lib/productUrl.ts`). Old links `/p/12` and renamed products are replaced by the
  correct address (`navigate(..., { replace: true })`). Bad id → "Product not found".
- **Gallery** (`ImageGallery`): thumbnails (point at one on a laptop), zoom into the spot under the mouse
  (`transform-origin`), click/tap = full-screen `ImageViewer` (native `<dialog>`, ← → keys, swipe,
  pinch-zoom). Phones: swipe + dots (`hooks/useSwipe.ts`). `hooks/useModalDialog.ts` is shared with the
  filter drawer.
- **Price block** (MRP crossed out, % off, "You save ₹…", taxes note), **stock badge** (In stock /
  Only N left / Out of stock), **breadcrumbs** (Home › Electronics › Audio › product).
- **Offers** from `GET /api/v1/products/{id}/offers`; hidden if that request fails (extra information).
- **Delivery**: pincode format checked in the browser, delivery date from
  `GET /api/v1/products/{id}/delivery?pincode=411039`; the last pincode is remembered.
- **Add to Cart / Buy Now**: `useCart()` now stores `{ productId: quantity }` in `localStorage`
  (`shopsphere.cart`, like the wishlist; two tabs stay in sync). Add to Cart becomes "Go to cart";
  Buy Now goes to `/cart`. The server cart comes in Episode 056.

### Part 2 (Episode 047)

- **Highlights** (bullet points under the buttons), **Description** (plain text, empty line = new
  paragraph, "Read more" after 300 characters — never HTML from the database) and **Specifications**
  (a real `<table>`, first 6 rows + "Show all").
- **Similar products**: `GET /api/v1/products/{id}/similar` in the homepage `ProductRail`.
- **Recently viewed**: `src/features/recent/useRecentlyViewed.ts` keeps only product ids in
  `localStorage` (`shopsphere.recent`, newest first, max 12, no repeats); fresh prices come from
  `GET /api/v1/products/by-ids?ids=…` in one request. "Clear" empties it.
- **Sticky buy bar** (phones): `hooks/useInView.ts` (IntersectionObserver) watches the big buttons;
  when they are off the screen, `StickyBuyBar` shows `<BuyButtons compact />` above the bottom nav.

## Design tokens

All colours, the font, the five type sizes, the extra `xs` breakpoint, the card radius and
shadow live once in `src/styles/index.css` inside `@theme { ... }`. Tailwind makes classes
from them: `bg-brand-600`, `text-muted`, `text-title`, `rounded-card`, `shadow-card`, `xs:grid-cols-2`.

## Design system (Episode 039)

Open `http://localhost:5173/design` (or the **Design system** link in the header) to see
every colour, the type scale, the components and the wireframes of the home, listing,
product and cart pages. The rules behind them are in `../docs/EP039_Storefront_UI_Design.md`.

| Type token     | Size | Use                      |
| -------------- | ---- | ------------------------ |
| `text-display` | 36px | hero headline            |
| `text-title`   | 24px | page title               |
| `text-heading` | 18px | section and card heading |
| `text-body`    | 15px | normal text              |
| `text-caption` | 13px | labels, small print      |

Components in `src/components/ui/`: `Button`, `Badge`, `Card`, `Input`, `Price`, `Rating`, `Skeleton`.

| Breakpoint | From   | Typical device       |
| ---------- | ------ | -------------------- |
| (base)     | 0      | phone                |
| `xs`       | 480px  | big phone, landscape |
| `sm`       | 640px  | small tablet         |
| `md`       | 768px  | tablet               |
| `lg`       | 1024px | laptop               |
| `xl`       | 1280px | desktop              |
| `2xl`      | 1536px | big screen           |

Mobile first: classes without a prefix are for phones, `md:` and up change bigger screens.
In development a badge at the bottom right shows the active breakpoint.

## Folder structure

```text
frontend/
├── index.html              # the one HTML page; React fills <div id="root">
├── vite.config.ts          # plugins (React, Tailwind), "@" alias, /api proxy
├── .env.example            # public VITE_ settings
└── src/
    ├── main.tsx            # starts React, React Query provider, font and CSS
    ├── api/                # typed API client, errors, React Query hooks (Episode 040)
    ├── router.tsx          # every URL → page (React Router, Episode 041)
    ├── env.d.ts            # types of the VITE_ variables
    ├── styles/index.css    # Tailwind + design tokens
    ├── components/
    │   ├── ui/             # building blocks: Button, Badge, Card, Input, Price, Rating, Skeleton, icons
    │   ├── product/        # ProductCard, ProductGrid, WishlistButton (Episode 044)
    │   ├── listing/        # ProductListing, FilterSidebar, SortBar, Pagination, FilterDrawer (Episode 045)
    │   ├── product-page/   # ImageGallery, ImageViewer, PriceBlock, OffersList, DeliveryCheck, BuyButtons (046), Specifications, SimilarProducts, RecentlyViewed, StickyBuyBar (047)
    │   ├── layout/         # AppLayout, AppHeader, SearchBar, menus, BottomNav, Container
    │   ├── wireframe/      # Box: dashed wireframe block
    │   └── dev/            # development helpers (BreakpointBadge, ApiDemo)
    ├── features/           # one folder per feature (cart, home, wishlist, ...)
    ├── hooks/              # reusable React hooks (useApiStatus, useDismiss, useModalDialog, useSwipe, useInView, useDebouncedValue)
    ├── lib/                # plain helpers: config, cn(), formatPrice()
    └── pages/              # one component per page (design/ = design system + wireframes)
```

Return to the [project overview](../README.md).

## Search (Episode 048)

- **Suggestions while typing** (`components/layout/SearchBar.tsx`): `hooks/useDebouncedValue.ts` waits
  250 ms after the last key, then `useSearchSuggestions` calls `GET /api/v1/search/suggestions`
  (each text is cached; an old request is cancelled). Groups: products, categories, brands, and always
  a last row "Search for …".
- **Keyboard** (ARIA combobox): ↓ ↑ move through the rows (wrap around), Enter opens the active row
  (or searches), Escape closes the list, a second Escape clears the box, Tab closes it.
  `features/search/suggestionOptions.ts` turns the groups into ONE flat list for the arrow keys.
- **No results** (`components/search/NoResults.tsx`): tips + popular categories + best sellers
  (`SearchHelp`, from `GET /api/v1/search/help`). An empty `/search` page shows `SearchHelp` too.

## Ratings & reviews (Episode 049)

- `components/reviews/Reviews.tsx` on the product page (`#reviews`, the rating under the product name links to it):
  `RatingSummary` (the average and one bar per star — click a bar to see only those reviews), the sort menu,
  `ReviewCard` (star badge, title, text, author, Verified Purchase, date, Helpful) and "Show more reviews".
- `useReviewSummary` and `useReviews` (`useInfiniteQuery`: every "Show more" adds the next page under the others).
- Writing reviews and voting need a login: the login page comes in Episode 052. Until then the Helpful button says
  "Log in to vote", and reviews can be written in Swagger.

## Review photos (Episode 050)

- `components/reviews/PhotoStrip.tsx`: a row of square thumbnails; a click opens the full-screen `ImageViewer`
  (Episode 046, now for any `{ url, alt_text }`). Used for "Customer photos" (`CustomerPhotos.tsx`,
  `useReviewPhotos`) and under every review (`review.photos`).
- `lib/media.ts` → `mediaUrl()`: `/media/...` in development (the Vite proxy sends `/media` to FastAPI), a full CDN
  address later.
- Uploading from the website comes with the login page (Episode 052); today photos are uploaded in Swagger.
