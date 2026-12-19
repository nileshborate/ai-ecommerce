// Settings for the browser app (Episode 038).
// Only PUBLIC values: everything here can be read by anybody in the bundle.
export const config = {
  appName: 'ShopSphere',
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? '/api/v1',
} as const;
