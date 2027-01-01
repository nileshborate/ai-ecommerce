import { fileURLToPath, URL } from 'node:url';
import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// https://vite.dev/config/
export default defineConfig({
  // react: JSX + fast refresh. tailwindcss: turns the classes we use into CSS.
  plugins: [react(), tailwindcss()],
  resolve: {
    // "@/components/ui/Button" instead of "../../components/ui/Button"
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  server: {
    port: 5173,
    // In development the browser calls http://localhost:5173/api/...,
    // and Vite forwards it to FastAPI on port 8000: same origin, no CORS needed.
    proxy: {
      '/api': 'http://localhost:8000',
      '/media': 'http://localhost:8000', // Episode 050: uploaded review photos
    },
  },
});
