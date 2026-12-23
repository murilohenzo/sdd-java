import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

const LOOPBACK = '127.0.0.1';

// The browser only talks to this server, so the API needs no CORS. `vite preview` reuses the proxy.
const apiUrl = process.env.API_URL ?? `http://${LOOPBACK}:8080`;

export default defineConfig({
  plugins: [react()],
  server: {
    host: LOOPBACK,
    proxy: { '/reservations': apiUrl },
  },
  preview: { host: LOOPBACK },
  test: { environment: 'jsdom' },
});
