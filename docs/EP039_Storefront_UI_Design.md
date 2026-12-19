# ShopSphere Storefront — UI Design (Episode 039)

Design first, code second. This document fixes **where things go** (wireframes) and
**how they look** (colours, type, components) before we build the real pages in
Episodes 041–053. Live version: `npm run dev` → `http://localhost:5173/#/design`.

## 1. Design rules

1. **Mobile first.** Most Indian shoppers buy on a phone. Design for 360–400px, then add columns.
2. **Few colours, each with one job.** Blue acts, amber sells, green confirms, red warns.
3. **Five text sizes only.** Importance comes from weight and colour, not from a new size.
4. **Reuse components.** A price looks the same on the card, the product page and the cart.
5. **Every value is a token** in `frontend/src/styles/index.css`. No hex codes inside components.

## 2. Wireframes

Low detail on purpose: boxes and labels, no colours or images.

### Home

```text
┌───────────────────────────────────────────┐
│ Logo        [ search ............ ]  👤 🛒 │  header
├───────────────────────────────────────────┤
│ ○ ○ ○ ○ ○ ○ ○ ○   category strip (scrolls)│
├───────────────────────────────────────────┤
│              HERO BANNER                  │  offer + button
├───────────────────────────────────────────┤
│ Deals of the day   [card][card][card]...  │  2 cols phone → 5 desktop
├───────────────────────────────────────────┤
│ [top category 1][top category 2][3]       │  1 col phone → 3 tablet
├───────────────────────────────────────────┤
│ footer: links • help • social             │
└───────────────────────────────────────────┘
```

### Listing (category or search results)

```text
│ breadcrumb • title • 124 results • sort ▾ │
├──────────┬────────────────────────────────┤
│ filters  │ [card][card][card][card]       │  phone: filters in a drawer,
│ category │ [card][card][card][card]       │  2 cols → 3 (md) → 4 (xl)
│ price    │                                │
│ rating   │         pagination             │
```

### Product details

```text
│ ┌──────────────┐  name • brand            │
│ │   gallery    │  ★★★★☆ 4.3 (12,840)      │
│ │ + thumbnails │  ₹1,299  ₹1,999  35% off │
│ └──────────────┘  size / colour • qty     │
│                   [Add to cart][Buy now]  │
│                   delivery • returns      │
├───────────────────────────────────────────┤
│ description • specifications              │
│ ratings & reviews                         │
│ similar products                          │
```

Phone: one column, gallery on top.

### Cart

```text
│ [img] name • price • qty − 1 + • remove   │ ┌ price details ┐
│ [img] name • price • qty − 1 + • remove   │ │ items  ₹2,598 │
│ [img] name • price • qty − 1 + • remove   │ │ discount −₹700│
│                                           │ │ delivery FREE │
│                                           │ │ total  ₹1,898 │
│                                           │ │ [Place order] │  sticky on desktop
```

Phone: summary below the items and a bottom bar with the total + Place order.

## 3. Colours

| Token                  | Hex               | Job                         |
| ---------------------- | ----------------- | --------------------------- |
| `brand-600`            | #1f57f5           | buttons, links, header      |
| `brand-50`             | #eef5ff           | selected items, "New" badge |
| `accent-500`           | #f59e0b           | Buy now, deals              |
| `success-600` / `-100` | #16a34a / #dcfce7 | in stock, % off             |
| `danger-600` / `-100`  | #dc2626 / #fee2e2 | errors, "Only 2 left"       |
| `star`                 | #f59e0b           | rating stars                |
| `ink`                  | #111827           | main text                   |
| `muted`                | #6b7280           | second text                 |
| `line`                 | #e5e7eb           | borders                     |
| `page` / `surface`     | #f1f3f6 / #ffffff | page background / cards     |

Text on white keeps a contrast of at least 4.5:1 (ink and muted pass; never grey on grey).

## 4. Typography (Inter)

| Token          | Size / line | Use                             |
| -------------- | ----------- | ------------------------------- |
| `text-display` | 36 / 40 px  | hero headline                   |
| `text-title`   | 24 / 32 px  | page title, big price           |
| `text-heading` | 18 / 28 px  | section and card heading, price |
| `text-body`    | 15 / 24 px  | normal text                     |
| `text-caption` | 13 / 20 px  | labels, badges, small print     |

## 5. Components (`frontend/src/components/ui/`)

| Component  | Variants / props                        | Used on                  |
| ---------- | --------------------------------------- | ------------------------ |
| `Button`   | primary • accent • outline • disabled   | everywhere               |
| `Badge`    | deal • new • success • danger • neutral | cards, product page      |
| `Card`     | white box, border, shadow, radius       | cards, filters, summary  |
| `Input`    | label • error (linked with `useId`)     | login, address, checkout |
| `Price`    | price • mrp → strike + % off • md / lg  | card, product, cart      |
| `Rating`   | value 0–5 • review count                | card, product, reviews   |
| `Skeleton` | any size, pulses while loading          | every list               |

Prices come from the API as text (`"1299.00"`) and are shown with `formatPrice()`
(`₹1,299`, `₹642.50`, `₹1,25,000`). The discount is rounded **down**.

## 6. Next

- Episode 040: typed API client (OpenAPI types, React Query, one error handler)
- Episode 041: real header and navigation from the header wireframe
