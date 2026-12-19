// Shapes of the API answers we use (Episode 038: written by hand.
// From Episode 040 these types are generated from the OpenAPI spec).

// Every list endpoint answers one page (backend Episode 021).
export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
  pages: number;
}

// Only the product fields this page needs for now.
export interface ProductSummary {
  id: number;
  name: string;
  price: string; // Decimal comes as text: "642.99", exact, no float rounding
}
