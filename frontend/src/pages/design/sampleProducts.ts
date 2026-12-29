import type { Product } from '@/api/types';

// Episode 044: fake products, one for every state a card can be in.
// The real data rarely shows all of them at once, so we test the card here on /design.
// (A tiny "storybook" without installing Storybook.)
const img = (text: string, id: number, is_main: boolean) => ({
  id,
  url: `https://placehold.co/600x600/png?text=${text}`,
  alt_text: null,
  position: is_main ? 0 : 1,
  is_main,
});

function sample(id: number, overrides: Partial<Product>): Product {
  const base: Product = {
    id,
    sku: `DEMO-${id}`,
    name: 'Demo product',
    description: null,
    brand: 'Demo',
    price: '799.00',
    mrp: '1299.00',
    rating: '4.3',
    rating_count: 1280,
    stock: 50,
    is_active: true,
    category: {
      id: 1,
      name: 'Electronics',
      slug: 'electronics',
      parent_id: null,
    },
    images: [img('DEMO', id * 10, true)],
    created_at: '2026-12-01T10:00:00Z',
    updated_at: '2026-12-01T10:00:00Z',
    in_stock: true,
    discount_percent: 38,
    savings: '500.00',
    slug: 'demo-product', // Episode 046: the API sends a slug now (TypeScript told us)
    highlights: [], // Episode 047: and highlights + specifications
    specifications: [],
    main_image_url: 'https://placehold.co/600x600/png?text=DEMO',
  };
  const product = { ...base, ...overrides };
  return {
    ...product,
    main_image_url: product.images.find((i) => i.is_main)?.url ?? null,
  };
}

export const SAMPLE_PRODUCTS: {
  label: string;
  product: Product;
  showDeal?: boolean;
}[] = [
  {
    label: 'Deal + 2nd image on hover',
    showDeal: true,
    product: sample(-1, {
      name: 'boAt Rockerz 450 Wireless Headphones',
      brand: 'boAt',
      images: [img('FRONT', -11, true), img('SIDE', -12, false)],
    }),
  },
  {
    label: 'Only 3 left',
    product: sample(-2, {
      name: 'Philips Electric Kettle 1.5 L',
      brand: 'Philips',
      stock: 3,
      price: '1499.00',
      mrp: '1499.00',
      discount_percent: 0,
    }),
  },
  {
    label: 'Out of stock',
    product: sample(-3, {
      name: 'Cello Gel Pen Pack of 10',
      brand: 'Cello',
      stock: 0,
      in_stock: false,
      price: '99.00',
      mrp: '120.00',
    }),
  },
  {
    label: 'Long name, no reviews',
    product: sample(-4, {
      name: 'Very long product name that keeps going to test that two lines are the limit and the rest is cut with dots',
      brand: null,
      rating: '0.0',
      rating_count: 0,
    }),
  },
  {
    label: 'No image',
    product: sample(-5, {
      name: 'Notebook A5 Ruled',
      brand: 'Classmate',
      images: [],
      price: '45.50',
      mrp: '60.00',
    }),
  },
];
