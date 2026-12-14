/**
 * The product's brand, in one place. Every user-visible product name, the
 * website, the tagline, and the logo files come from here, so a rename is a
 * change to this file (and the files in `../assets`).
 */

const name = 'Relintia';
const trademark = '™';
const domain = 'relintia.com';
/** Relintia's own server: it serves the app and every backend route. */
const serverOrigin = `https://app.${domain}`;

export const BRAND = {
  /** The bare product name, for places that must not carry a mark (ids, file names, bundle names). */
  name,
  /** The trademark sign that follows the name wherever people read it. */
  trademark,
  /** The product name as people read it: always with the trademark sign. */
  displayName: `${name}${trademark}`,
  /** The public website's domain. */
  domain,
  /** The public website. */
  website: `https://${domain}`,
  /** One-line description for page titles, meta tags and store listings. */
  tagline: `${name}${trademark} replaces 27+ apps with a cohesive, fast, workspace for your whole company.`,
  /** Short description for the window title and manifest. */
  description: `${name}${trademark} workspace`,
  /**
   * Relintia's own backend. One server (see `docs/relintia/self-hosting.md`)
   * serves the app and every backend route on one origin, under the same path
   * prefixes as the local stack's proxy (`/auth`, `/dss`, `/sync`, ...).
   */
  backend: {
    /** The server's public origin. */
    origin: serverOrigin,
  },
  colors: {
    /** The logo's color. */
    accent: '#7C5CFF',
    /** The app icon's tile. */
    ink: '#121212',
  },
  /** Logo files, relative to `packages/brand/assets`. */
  logos: {
    /** Monochrome mark that follows `currentColor`, for icons inside the app. */
    mark: 'relintia-mark.svg',
    /** The mark in the brand color. */
    logo: 'relintia-logo.svg',
    /** The mark on its rounded tile: favicon and app icon. */
    appIcon: 'relintia-app-icon.svg',
    /** Full-bleed square tile, for platforms that round the corners themselves. */
    appIconSquare: 'relintia-app-icon-square.svg',
  },
} as const;

export type Brand = typeof BRAND;
