import { defineConfig } from 'vite';

export default defineConfig({
  // No root override — index.html is at project root
  server: {
    port: 5174,
    open: true,
    // Allow fetching local JSON files
    fs: { allow: ['..'] },
  },
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
  },
  // Expose src/data as static assets
  publicDir: 'public',
});
