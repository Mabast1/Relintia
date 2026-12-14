# Draws the Relintia mark and writes the SVGs in ../assets.
# Usage: python3 design-logo.py ../assets   (needs `pip install shapely`)
import sys, os
from shapely.geometry import box, LineString, Point, Polygon, MultiPolygon
from shapely.ops import unary_union

ACCENT = "#7C5CFF"
INK = "#121212"

def rrect(x0, y0, x1, y1, r):
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=24)

def pill(p0, p1, r):
    return LineString([p0, p1]).buffer(r, quad_segs=24)

W, H = 474, 498
bowl = rrect(0, 0, W, 352, 112)
stem = pill((64, 200), (64, H - 64), 64)
leg = pill((330, 300), (W - 66, H - 64), 64)
outer = unary_union([bowl, stem, leg])
# soften the inside corners where the stem and leg meet the bowl
outer = outer.buffer(44, quad_segs=16).buffer(-44, quad_segs=16)

screen = rrect(98, 96, 376, 262, 52)
eye_l = pill((190, 152), (190, 204), 21)
eye_r = pill((284, 152), (284, 204), 21)
mark = unary_union([outer.difference(screen), eye_l, eye_r])

minx, miny, maxx, maxy = mark.bounds

def ring(coords):
    pts = list(coords)[:-1]
    s = "M" + " ".join(f"{x - minx:.1f} {y - miny:.1f}" for x, y in pts[:1])
    s += "L" + " ".join(f"{x - minx:.1f} {y - miny:.1f}" for x, y in pts[1:]) + "Z"
    return s

def path_d(geom):
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    out = []
    for p in polys:
        out.append(ring(p.exterior.coords))
        for i in p.interiors:
            out.append(ring(i.coords))
    return "".join(out)

d = path_d(mark.simplify(0.25))
mw, mh = maxx - minx, maxy - miny
vb = f"0 0 {mw:.1f} {mh:.1f}"

out = sys.argv[1]
os.makedirs(out, exist_ok=True)

def write(name, body):
    with open(os.path.join(out, name), "w") as f:
        f.write(body)

# Monochrome mark that follows currentColor (in-app icons).
write("relintia-mark.svg",
      f'<svg width="100%" height="100%" fill="currentColor" fill-rule="evenodd" viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">\n  <path d="{d}"/>\n</svg>\n')
# Color mark.
write("relintia-logo.svg",
      f'<svg width="{mw:.0f}" height="{mh:.0f}" viewBox="{vb}" fill="none" xmlns="http://www.w3.org/2000/svg">\n  <path fill="{ACCENT}" fill-rule="evenodd" d="{d}"/>\n</svg>\n')

# App icon: mark centered on a dark rounded tile.
S = 1024
scale = (S * 0.58) / mh
tx = (S - mw * scale) / 2
ty = (S - mh * scale) / 2
write("relintia-app-icon.svg",
      f'<svg width="{S}" height="{S}" viewBox="0 0 {S} {S}" fill="none" xmlns="http://www.w3.org/2000/svg">\n'
      f'  <rect width="{S}" height="{S}" rx="232" fill="{INK}"/>\n'
      f'  <path transform="translate({tx:.1f} {ty:.1f}) scale({scale:.4f})" fill="{ACCENT}" fill-rule="evenodd" d="{d}"/>\n</svg>\n')
# Full-bleed square variant (for platforms that apply their own mask, e.g. iOS/Android).
write("relintia-app-icon-square.svg",
      f'<svg width="{S}" height="{S}" viewBox="0 0 {S} {S}" fill="none" xmlns="http://www.w3.org/2000/svg">\n'
      f'  <rect width="{S}" height="{S}" fill="{INK}"/>\n'
      f'  <path transform="translate({tx:.1f} {ty:.1f}) scale({scale:.4f})" fill="{ACCENT}" fill-rule="evenodd" d="{d}"/>\n</svg>\n')
print(len(d), vb)
