"""Small helper library for engraving-style SVG art (original line work, no third-party artwork).

Principles used to avoid the flat 'cartoon' look: hairline strokes (0.3-1.2 px), tone from hatching and
stippling instead of flat fills, swelling/tapering lines, and only the Hexenwald palette.
"""
import math, random

TIEF, MOOS, TANNE, EFEU = "#111713", "#26372B", "#354A38", "#52664A"
BRONZE, PERG, NEBEL, KOHLE, MOND = "#927B4F", "#C4B99B", "#858B7C", "#202521", "#D5D4C3"

RUNE_PATH = "/usr/share/fonts/truetype/noto/NotoSansRunic-Regular.ttf"
FUTHARK = "ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ"   # the 24 Elder Futhark runes in their traditional order


class Svg:
    """Tiny SVG builder with unique clip-path ids."""
    def __init__(self, w, h, vb=None):
        self.w, self.h, self.vb = w, h, vb or (0, 0, w, h)
        self.defs, self.body, self._n = [], [], 0

    def uid(self, p="c"):
        self._n += 1
        return f"{p}{self._n}"

    def add(self, s): self.body.append(s)
    def define(self, s): self.defs.append(s)

    def render(self):
        x, y, w, h = self.vb
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{self.w}" height="{self.h}">'
                f'<defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>\n')


def f(v): return f"{v:.2f}".rstrip("0").rstrip(".")


def poly(points, close=False):
    d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in points)
    return d + ("Z" if close else "")


def line(x1, y1, x2, y2, color=BRONZE, w=0.8, op=1.0):
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>'


def path(d, stroke=BRONZE, w=0.8, fill="none", op=1.0, extra=""):
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{w}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}" {extra}/>'


def hatch(svg, clip_d, box, spacing=2.0, angle=45, color=PERG, w=0.35, op=0.7, cross=False):
    """Parallel hatching clipped to the closed path `clip_d`; `box` = (x0, y0, x1, y1) covering it."""
    cid = svg.uid("h")
    svg.define(f'<clipPath id="{cid}"><path d="{clip_d}"/></clipPath>')
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = math.hypot(x1 - x0, y1 - y0) / 2 + 2
    out = []
    for a in ([angle, angle + 90] if cross else [angle]):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        n = int(2 * r / spacing)
        for i in range(n + 1):
            off = -r + i * spacing
            px, py = cx - sa * off, cy + ca * off
            out.append(line(px - ca * r, py - sa * r, px + ca * r, py + sa * r, color, w, op))
    return f'<g clip-path="url(#{cid})">{"".join(out)}</g>'


def taper(points, w0, w1, bulge=0.0):
    """Polygon for a swelling/tapering stroke along `points` (engraver's burin line)."""
    n = len(points)
    left, right = [], []
    for i, (x, y) in enumerate(points):
        a = points[max(i - 1, 0)]; b = points[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        t = i / max(n - 1, 1)
        w = (w0 + (w1 - w0) * t) * (1 + bulge * math.sin(math.pi * t)) / 2
        left.append((x + nx * w, y + ny * w)); right.append((x - nx * w, y - ny * w))
    return poly(left + right[::-1], close=True)


def spiral(cx, cy, R, turns=1.35, k=0.30, start=-math.pi / 2, n=60, cw=True):
    """Logarithmic scroll curl; first point is at the top of the circle heading +x."""
    pts = []
    sgn = 1 if cw else -1
    for i in range(n + 1):
        t = i / n
        th = start + sgn * t * turns * 2 * math.pi
        r = R * math.exp(-k * t * turns * 2 * math.pi)
        pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    return pts


def scroll(x, y, length, R, cw=True, w0=2.2, w1=0.35, turns=1.3):
    """Stem of `length` running +x from (x, y) that ends in a tapered curl of radius R."""
    stem = [(x + length * i / 12, y) for i in range(12)]
    sp = spiral(x + length, y + (R if cw else -R), R, turns=turns, cw=cw)
    pts = stem + sp
    return pts, taper(pts, w0, w1, bulge=0.15)


def oak_leaf(svg, L=22, W=8, lobes=3, vein=True, hatch_shade=True, outline=BRONZE, ink=PERG):
    """A veined, lobed oak leaf laid along +x from the origin; returns an SVG group (local coordinates)."""
    top, bot = [], []
    N = 48
    for i in range(N + 1):
        t = i / N
        env = math.sin(math.pi * t) ** 0.65
        lob = 0.80 + 0.20 * math.cos(2 * math.pi * lobes * t + math.pi * 0.35)
        w = W * env * lob * (1.05 - 0.25 * t)
        top.append((L * t, -w)); bot.append((L * t, w))
    d = poly(top + bot[::-1], close=True)
    parts = [path(d, outline, 0.7, fill=KOHLE)]
    if hatch_shade:
        lower = poly([(L * i / N, bot[i][1]) for i in range(N + 1)] + [(L, 0), (0, 0)], close=True)
        parts.append(hatch(svg, lower, (0, -W, L, W), spacing=2.0, angle=62, color=EFEU, w=0.5, op=0.85))
    if vein:
        parts.append(line(-3, 0, L * 0.92, 0, ink, 0.55))
        for k in range(lobes):
            t = (k + 0.7) / (lobes + 0.35)
            x = L * t
            ey = W * 0.55 * math.sin(math.pi * t) ** 0.6
            parts.append(line(x - L * 0.06, 0, x + L * 0.07, -ey, ink, 0.3, 0.85))
            parts.append(line(x - L * 0.06, 0, x + L * 0.07, ey, ink, 0.3, 0.85))
    return "<g>" + "".join(parts) + "</g>"


def acorn(svg, s=1.0):
    """Small acorn, cap cross-hatched, nut with burin lines; origin at the stem."""
    cap = "M-6 6 C-7 -1 -3 -4 0 -4 C3 -4 7 -1 6 6 Z"
    nut = "M-5 6.5 C-6 13 -2 19 0 20 C2 19 6 13 5 6.5 Z"
    parts = [path(nut, BRONZE, 0.7, fill=KOHLE)]
    parts += [path(f"M{x} 8 C{x * 0.9} 13 {x * 0.4} 17 0 19.2", PERG, 0.3, op=0.8) for x in (-3.2, -1.6, 1.6, 3.2)]
    parts += [path(cap, BRONZE, 0.8, fill=KOHLE), hatch(svg, cap, (-7, -4, 7, 7), 1.3, 45, PERG, 0.35, 0.8, cross=True),
              line(0, -4, 0.5, -8, BRONZE, 0.9)]
    return f'<g transform="scale({s})">' + "".join(parts) + "</g>"


def beads(x1, y, x2, step=6, r=0.9, color=PERG, op=0.9):
    out = []
    x = x1
    while x <= x2:
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{color}" opacity="{op}"/>')
        x += step
    return "".join(out)


def stipple(svg, clip_d, box, n, rmin=0.25, rmax=0.6, color=PERG, op=0.6, seed=1):
    cid = svg.uid("s")
    svg.define(f'<clipPath id="{cid}"><path d="{clip_d}"/></clipPath>')
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    dots = []
    for _ in range(n):
        dots.append(f'<circle cx="{f(rnd.uniform(x0, x1))}" cy="{f(rnd.uniform(y0, y1))}" r="{f(rnd.uniform(rmin, rmax))}" fill="{color}" opacity="{op}"/>')
    return f'<g clip-path="url(#{cid})">{"".join(dots)}</g>'


# ------------------------------------------------------------------ runes as outlines (no font needed at runtime)
_font = None


def rune_ring(cx, cy, radius, size, color=PERG, op=0.95, count=24):
    """The 24 Elder Futhark runes around a circle, as vector outlines from Noto Sans Runic (SIL OFL)."""
    global _font
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.boundsPen import BoundsPen
    if _font is None:
        _font = TTFont(RUNE_PATH)
    gs, cmap, upm = _font.getGlyphSet(), _font.getBestCmap(), _font["head"].unitsPerEm
    sc = size / upm
    out = []
    for k, ch in enumerate(FUTHARK[:count]):
        g = gs[cmap[ord(ch)]]
        bp = BoundsPen(gs); g.draw(bp)
        x0, y0, x1, y1 = bp.bounds
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        sp = SVGPathPen(gs)
        g.draw(TransformPen(sp, (sc, 0, 0, -sc, -mx * sc, my * sc)))   # centre on bounds, flip y
        ang = k * 360 / count
        out.append(f'<g transform="translate({f(cx)} {f(cy)}) rotate({f(ang)}) translate(0 {f(-radius)})">'
                   f'<path d="{sp.getCommands()}" fill="{color}" opacity="{op}"/></g>')
    return "".join(out)


def crescent(cx, cy, h, fill=MOND, thick=0.45, facing="left"):
    """Crescent of half-height h. Outer arc is a half circle; inner arc has a larger radius."""
    rin = h * (1.0 + 1.0 / max(thick, 0.1) * 0.35)
    sw_out, sw_in = (0, 1) if facing == "left" else (1, 0)
    d = f"M{f(cx)} {f(cy-h)} A{f(h)} {f(h)} 0 0 {sw_out} {f(cx)} {f(cy+h)} A{f(rin)} {f(rin)} 0 0 {sw_in} {f(cx)} {f(cy-h)} Z"
    return f'<path d="{d}" fill="{fill}"/>'
