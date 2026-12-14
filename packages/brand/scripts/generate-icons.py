"""Renders favicons and app icons from the brand SVGs in ../assets.

Usage: python3 packages/brand/scripts/generate-icons.py
Needs: pip install cairosvg pillow
"""
import io
import shutil
from pathlib import Path

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
ASSETS = ROOT / "packages/brand/assets"
TILE = ASSETS / "relintia-app-icon.svg"
SQUARE = ASSETS / "relintia-app-icon-square.svg"
WEB_PUBLIC = ROOT / "apps/web/public"
TAURI_ICONS = ROOT / "apps/web/tauri/src-tauri/icons"


def png(svg: Path, size: int) -> Image.Image:
    data = cairosvg.svg2png(url=str(svg), output_width=size, output_height=size)
    return Image.open(io.BytesIO(data)).convert("RGBA")


def save(svg: Path, size: int, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    png(svg, size).save(dest)


def ico(svg: Path, dest: Path, sizes=(16, 24, 32, 48, 64, 128, 256)) -> None:
    png(svg, 256).save(dest, sizes=[(s, s) for s in sizes])


# Web app: favicon, PWA and touch icons. The favicon SVG is the tile so it
# reads on light and dark tabs.
for folder in (WEB_PUBLIC, WEB_PUBLIC / "dev", WEB_PUBLIC / "local"):
    if folder.exists():
        shutil.copy(TILE, folder / "favicon.svg")
ico(TILE, WEB_PUBLIC / "favicon.ico")
save(TILE, 192, WEB_PUBLIC / "logo192.png")
save(TILE, 512, WEB_PUBLIC / "logo512.png")
save(TILE, 512, WEB_PUBLIC / "icon.png")
save(SQUARE, 180, WEB_PUBLIC / "apple-touch-icon.png")
shutil.copy(ASSETS / "relintia-logo.svg", WEB_PUBLIC / "relintia-logo.svg")

# Desktop app icons (Linux, Windows, macOS fallback).
save(TILE, 1254, TAURI_ICONS / "app-icon.png")
for size in (32, 64, 128):
    save(TILE, size, TAURI_ICONS / f"{size}x{size}.png")
save(TILE, 256, TAURI_ICONS / "128x128@2x.png")
save(TILE, 512, TAURI_ICONS / "icon.png")
for size in (30, 44, 71, 89, 107, 142, 150, 284, 310):
    save(TILE, size, TAURI_ICONS / f"Square{size}x{size}Logo.png")
save(TILE, 50, TAURI_ICONS / "StoreLogo.png")
for size in (16, 32, 128, 256, 512):
    save(TILE, size, TAURI_ICONS / f"icon.iconset/icon_{size}x{size}.png")
    save(TILE, size * 2, TAURI_ICONS / f"icon.iconset/icon_{size}x{size}@2x.png")
ico(TILE, TAURI_ICONS / "icon.ico")
png(TILE, 1024).save(TAURI_ICONS / "icon.icns")

print("icons written")

# In-app icon: the mark on a square canvas, following currentColor. The
# favicon is drawn from it in the person's accent color, with a badge variant.
import re

mark_svg = (ASSETS / "relintia-mark.svg").read_text()
d = re.search(r' d="([^"]+)"', mark_svg).group(1)
w, h = (float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', mark_svg).groups())
side = max(w, h) * 1.04
ox, oy = (side - w) / 2, (side - h) / 2
vb = f"{-ox:.1f} {-oy:.1f} {side:.1f} {side:.1f}"
ICON_DIR = ROOT / "apps/web/src/components/icon"
(ICON_DIR / "brand-logo.svg").write_text(
    f'<svg width="100%" height="100%" fill="currentColor" fill-rule="evenodd" viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">\n'
    f'  <path d="{d}"/>\n</svg>\n'
)
r = side * 5 / 24
cx = -ox + side * 21 / 24
cy = -oy + side * 3 / 24
(ICON_DIR / "brand-logo-badge.svg").write_text(
    f'<svg width="100%" height="100%" fill="currentColor" fill-rule="evenodd" viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">\n'
    f'  <defs>\n    <mask id="brand-logo-badge-hole">\n'
    f'      <rect x="{-ox:.1f}" y="{-oy:.1f}" width="{side:.1f}" height="{side:.1f}" fill="white"/>\n'
    f'      <circle r="{r:.1f}" cx="{cx:.1f}" cy="{cy:.1f}" fill="black"/>\n    </mask>\n  </defs>\n'
    f'  <path mask="url(#brand-logo-badge-hole)" d="{d}"/>\n</svg>\n'
)
print("in-app icons written")

# Outline of the mark, for the empty-chat greeting's idle state.
(ICON_DIR / "brand-logo-wireframe.svg").write_text(
    f'<svg width="100%" height="100%" fill="none" stroke="currentColor" stroke-width="{side / 60:.1f}" stroke-linejoin="round" viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">\n'
    f'  <path d="{d}"/>\n</svg>\n'
)
print("wireframe written")
