/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string;
  readonly VITE_APP_NAME: string;
  readonly VITE_APP_VERSION: string;
  readonly VITE_LOW_STOCK_THRESHOLD: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
