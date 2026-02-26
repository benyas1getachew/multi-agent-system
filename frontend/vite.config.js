import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// dev server proxies api + ws calls to the fastapi backend so the browser
// talks to one origin.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/submit": "http://localhost:8000",
      "/status": "http://localhost:8000",
      "/trace": "http://localhost:8000",
      "/ws": { target: "ws://localhost:8000", ws: true },
    },
  },
});
