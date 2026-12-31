import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  build: { assetsInlineLimit: 0 }, // the page's security policy blocks data: addresses, so small fonts stay files
  test: { environment: "jsdom", css: true }, // css: theme.test.ts reads the styles
});
