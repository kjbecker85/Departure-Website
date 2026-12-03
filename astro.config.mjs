// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import react from '@astrojs/react';
import tailwindcss from '@tailwindcss/vite';

// https://astro.build/config
export default defineConfig({
  site: 'https://departure.engagequalia.com',
  integrations: [
    // Leave out pages that are not for search: the private dashboard, the invite page a friend's link opens,
    // and the help links, which only forward to videos.
    sitemap({ filter: (page) => !/\/(admin|join|help)\//.test(page) }),
    react(),
  ],
  vite: {
    plugins: [tailwindcss()]
  }
});