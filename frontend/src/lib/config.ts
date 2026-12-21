// Settings for the browser app (Episode 038, changed in Episode 040).
// Only PUBLIC values: everything here can be read by anybody in the bundle.
export const config = {
  appName: 'ShopSphere',
  // Where FastAPI lives. Empty = the same origin as the page, so in development
  // "/api/v1/..." goes through the Vite proxy to http://localhost:8000.
  apiOrigin: import.meta.env.VITE_API_ORIGIN ?? '',
} as const;
