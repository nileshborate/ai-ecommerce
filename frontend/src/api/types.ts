import type { components, paths } from './schema';

// Short names for the generated types (Episode 040).
// schema.d.ts is made from FastAPI's /openapi.json: run "npm run api:types", never edit it by hand.
type Schemas = components['schemas'];

export type Product = Schemas['ProductRead'];
export type ProductPage = Schemas['Page_ProductRead_'];
export type ProductSort = Schemas['ProductSort'];
export type Category = Schemas['CategoryRead'];
export type CategoryNode = Schemas['CategoryTree'];
export type HomeData = Schemas['HomeRead']; // Episode 043: GET /api/v1/home
export type BrandCount = Schemas['BrandCount'];
export type ProductFacets = Schemas['ProductFacets']; // Episode 045: brand counts + price range
export type ProductImage = Schemas['ProductImageRead']; // Episode 046: the gallery
export type Offer = Schemas['Offer']; // Episode 046: bank offer, EMI, free delivery
export type DeliveryEstimate = Schemas['DeliveryEstimate']; // Episode 046: pincode check
export type ProductSpec = Schemas['ProductSpec']; // Episode 047: one row of the specifications table
export type SearchSuggestions = Schemas['SearchSuggestions']; // Episode 048: the search dropdown
export type PopularCategory = Schemas['PopularCategory']; // Episode 048: "no results" help
export type Review = Schemas['ReviewRead']; // Episode 049: one customer review
export type ReviewSummary = Schemas['ReviewSummary']; // Episode 049: average + star bars
export type ReviewSort = Schemas['ReviewSort']; // Episode 049: 'recent' | 'helpful' | 'highest' | 'lowest'
export type ReviewPhoto = Schemas['ReviewPhotoPublic']; // Episode 050: an approved photo
export type GalleryPhoto = Schemas['GalleryPhoto']; // Episode 050: "Customer photos"

// The query string of GET /api/v1/products: page, size, category, q, sort ...
export type ProductQuery = NonNullable<
  paths['/api/v1/products']['get']['parameters']['query']
>;
