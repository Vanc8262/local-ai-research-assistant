import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react(), {
    name: "only-woff2", // KaTeX has each font three times, and every browser that can show this page takes the first
    enforce: "pre",
    transform: (code, id) => (id.includes("katex") && id.endsWith(".css")
      ? code.replace(/,\s*url\([^)]*\.(woff|ttf)\)\s*format\("\w+"\)/g, "") : undefined),
  }],
  build: {
    assetsInlineLimit: 0, // the page's security policy blocks data: addresses, so small fonts stay files
    chunkSizeWarningLimit: 900, // KaTeX is a third of it, and the page comes from the same PC
  },
  test: { environment: "jsdom", css: true }, // css: theme.test.ts reads the styles
});
