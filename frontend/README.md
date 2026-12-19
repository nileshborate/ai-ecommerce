# ShopSphere Frontend — React + TypeScript + Vite + Tailwind CSS

The customer storefront of ShopSphere (Phase 7 of the series). Set up in **Episode 038**.

## Requirements

- Node.js **22.12+** (or 20.19+) and npm — check with `node --version`
- The FastAPI backend running on port 8000 (see `../backend/README.md`)

## Run

From `ai-ecommerce/frontend/`:

```powershell
npm install        # first time, and after package.json changes
npm run dev        # http://localhost:5173
```

| Command             | What it does                             |
| ------------------- | ---------------------------------------- |
| `npm run dev`       | development server with instant reload   |
| `npm run typecheck` | TypeScript checks every file (`tsc -b`)  |
| `npm run lint`      | oxlint: common bugs and React hook rules |
| `npm run build`     | type check + production files in `dist/` |
| `npm run preview`   | serves `dist/` locally to try the build  |

## How the browser reaches the API

In development the app calls `/api/v1/...` on its own origin (port 5173), and the
Vite proxy forwards it to FastAPI on port 8000 (`vite.config.ts`). Same origin: no
CORS needed. `VITE_API_BASE_URL` (see `.env.example`) can point somewhere else.

> Everything that starts with `VITE_` ends up in the browser bundle. **Never put a secret there.**

## Design tokens

All colours, the font, the extra `xs` breakpoint, the card radius and shadow live once
in `src/styles/index.css` inside `@theme { ... }`. Tailwind makes classes from them:
`bg-brand-600`, `text-muted`, `rounded-card`, `shadow-card`, `xs:grid-cols-2`.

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
    ├── main.tsx            # starts React, loads the font and the CSS
    ├── App.tsx             # the app shell
    ├── env.d.ts            # types of the VITE_ variables
    ├── styles/index.css    # Tailwind + design tokens
    ├── components/
    │   ├── ui/             # small building blocks: Button, ...
    │   ├── layout/         # Container, AppHeader, ...
    │   └── dev/            # development helpers (BreakpointBadge)
    ├── features/           # one folder per feature (catalog, cart, auth, ...)
    ├── hooks/              # reusable React hooks (useApiStatus)
    ├── lib/                # plain helpers: config, cn()
    ├── pages/              # one component per page
    └── types/              # TypeScript types of API answers
```

Return to the [project overview](../README.md).
