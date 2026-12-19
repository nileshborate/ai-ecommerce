/// <reference types="vite/client" />

// Episode 038: the VITE_ variables we use, with their types.
interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
