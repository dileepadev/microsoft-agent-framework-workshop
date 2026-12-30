import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// `base` is passed at build time, because it depends on where the files go:
//   Vercel, or any domain of its own    npm run build
//   A folder of another site            npm run build -- --base=/some/path/
export default defineConfig({
  plugins: [react()],
  server: { port: 5173 },
});
