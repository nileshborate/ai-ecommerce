import { Box } from '@/components/wireframe/Box';

// Episode 039: low-detail wireframes of the four main store pages.
// They follow the real breakpoints: resize the browser and the layout changes.

function HeaderBar() {
  return (
    <Box
      label="Header: logo • search • account • cart"
      className="flex-row items-center"
    >
      <span className="ml-auto hidden gap-2 sm:flex">
        <Box className="h-8 w-24 min-h-0" />
        <Box className="h-8 w-12 min-h-0" />
      </span>
    </Box>
  );
}

export function HomeWireframe() {
  return (
    <div className="flex flex-col gap-3">
      <HeaderBar />
      <Box label="Category strip (scrolls on phone)">
        <div className="flex gap-2 overflow-hidden">
          {Array.from({ length: 8 }, (_, i) => (
            <Box key={i} className="size-12 min-h-0 shrink-0" />
          ))}
        </div>
      </Box>
      <Box label="Hero banner: offer + button" className="h-36 md:h-52" />
      <Box label="Deals of the day">
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-5">
          {Array.from({ length: 5 }, (_, i) => (
            <Box key={i} label="Product card" className="h-28" />
          ))}
        </div>
      </Box>
      <div className="grid gap-3 md:grid-cols-3">
        <Box label="Top category 1" className="h-24" />
        <Box label="Top category 2" className="h-24" />
        <Box label="Top category 3" className="h-24" />
      </div>
      <Box label="Footer: links • help • social" className="h-16" />
    </div>
  );
}

export function ListingWireframe() {
  return (
    <div className="flex flex-col gap-3">
      <HeaderBar />
      <Box
        label="Breadcrumb • title • result count • sort"
        className="flex-row flex-wrap items-center"
      />
      <div className="grid gap-3 lg:grid-cols-[14rem_1fr]">
        <Box
          label="Filters: category • price • rating (drawer on phone)"
          className="h-16 lg:h-96"
        />
        <div className="grid grid-cols-2 gap-2 md:grid-cols-3 xl:grid-cols-4">
          {Array.from({ length: 8 }, (_, i) => (
            <Box
              key={i}
              label="Image • name • rating • price"
              className="h-40"
            />
          ))}
        </div>
      </div>
      <Box label="Pagination" className="mx-auto w-64" />
    </div>
  );
}

export function ProductWireframe() {
  return (
    <div className="flex flex-col gap-3">
      <HeaderBar />
      <div className="grid gap-3 md:grid-cols-2">
        <Box label="Image gallery + thumbnails" className="h-64 md:h-96" />
        <div className="flex flex-col gap-3">
          <Box label="Name • brand" />
          <Box label="Rating • review count" />
          <Box label="Price • MRP • % off" />
          <Box label="Variants (size, colour) • quantity" className="h-20" />
          <div className="grid grid-cols-2 gap-2">
            <Box label="Add to cart" />
            <Box label="Buy now" />
          </div>
          <Box label="Delivery • returns • seller" className="h-16" />
        </div>
      </div>
      <Box label="Description • specifications" className="h-28" />
      <Box label="Ratings & reviews" className="h-28" />
      <Box label="Similar products" className="h-24" />
    </div>
  );
}

export function CartWireframe() {
  return (
    <div className="flex flex-col gap-3">
      <HeaderBar />
      <div className="grid gap-3 lg:grid-cols-[1fr_20rem]">
        <div className="flex flex-col gap-2">
          {Array.from({ length: 3 }, (_, i) => (
            <Box
              key={i}
              label="Item: image • name • price • quantity • remove"
              className="h-24"
            />
          ))}
        </div>
        <Box
          label="Price details: items • discount • delivery • total + Place order"
          className="h-48 lg:sticky lg:top-4"
        />
      </div>
      <Box
        label="Phone only: bottom bar with total + Place order"
        className="lg:hidden"
      />
    </div>
  );
}
