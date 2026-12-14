import { BRAND } from '@macro-inc/brand';
import type { Plugin } from 'vite';

/** The web app manifest, written from the brand so a rename needs no edit here. */
export function brandManifestJson(): string {
  return JSON.stringify(
    {
      short_name: BRAND.name,
      name: BRAND.displayName,
      description: BRAND.tagline,
      icons: [
        { src: './favicon.svg', sizes: 'any', type: 'image/svg+xml' },
        { src: './logo192.png', sizes: '192x192', type: 'image/png' },
        { src: './logo512.png', sizes: '512x512', type: 'image/png' },
      ],
      start_url: '.',
      display: 'standalone',
      theme_color: '#000000',
      background_color: '#ffffff',
    },
    null,
    2
  );
}

/** Serves `/manifest.json` in dev and emits it in builds. */
export function brandManifest(): Plugin {
  return {
    name: 'brand-manifest',
    configureServer(server) {
      server.middlewares.use('/manifest.json', (_req, res) => {
        res.setHeader('Content-Type', 'application/manifest+json');
        res.end(brandManifestJson());
      });
    },
    generateBundle() {
      this.emitFile({
        type: 'asset',
        fileName: 'manifest.json',
        source: brandManifestJson(),
      });
    },
  };
}
