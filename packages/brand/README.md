# @macro-inc/brand

The single source of the product's brand: name, trademark sign, website,
tagline, colors and logo files.

- Code reads `BRAND` from `@macro-inc/brand`. User-visible text uses
  `BRAND.displayName` (the name with its ™ sign); ids and file names use
  `BRAND.name`.
- Interface messages in `apps/web/src/lib/i18n/locales` write the product name
  as `{{brand}}`; `t()` fills it from `BRAND.displayName`.
- `assets/` holds the logo SVGs. `scripts/generate-icons.py` renders the
  favicons and app icons for the web and desktop apps from
  `assets/relintia-app-icon.svg`.

- `BRAND.backend.origin` is Relintia's own server. The web app's hosted
  service URLs (`apps/web/src/lib/core/constant/servers.ts`) and the dev
  server's API proxy are built from it. Setting that server up is in
  [`docs/relintia/self-hosting.md`](../../docs/relintia/self-hosting.md).

To rename the product, change `src/index.ts`, replace the SVGs in `assets/`,
and run `python3 packages/brand/scripts/generate-icons.py`.

## Not driven by this package yet

These still carry the previous name and need their own change:

- Native shells: `productName`, bundle identifiers, deep-link schemes, and the
  desktop release workflows (`Macro.app`, `Macro-<version>-*` artifacts) are
  tied together, so renaming the installed app needs a release-pipeline and
  updater migration. Window titles and iOS permission prompts already say
  Relintia™. The macOS `Assets.car`/`Macro.icon` artwork needs Xcode
  (`icons/macos/regenerate.sh`).
- Backend text (emails, notifications, agent prompts in `crates/` and
  `services/`), the marketing site (`apps/marketing`), and the docs site
  (`apps/docs`).
- Internal identifiers (package scopes, crate names, hosts, storage keys) stay
  as they are on purpose.
