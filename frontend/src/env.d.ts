/// <reference types="vite/client" />

// The VITE_ variables we use, with their types (Episode 038, changed in Episode 040).
interface ImportMetaEnv {
  readonly VITE_API_ORIGIN?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
