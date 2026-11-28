import { defineConfig } from "astro/config";
import sitemap from "@astrojs/sitemap";

export default defineConfig({
  site: "https://elymas.github.io",
  base: "/promptwise-guide",
  srcDir: "./site",
  publicDir: "./release-assets",
  trailingSlash: "always",
  output: "static",
  redirects: {
    "/prompts": "/promptwise-guide/#collection",
    "/examples": "/promptwise-guide/#collection",
  },
  integrations: [sitemap()],
});
