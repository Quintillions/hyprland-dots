#!/usr/bin/env python3
"""Engraving-style Hexenwald art for Eww, Waybar and Rofi (original line work).
Usage: python3 tools/gen_engravings.py <repo-root>   (Rofi PNGs need rsvg-convert)"""
import sys, math, pathlib, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from engrave import *

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
EWW, BAR, ROFI = ROOT / "config/eww/assets", ROOT / "config/waybar/assets", ROOT / "config/rofi/assets"
for d in (EWW, BAR, ROFI):
    d.mkdir(parents=True, exist_ok=True)


def save(d, name, svg):
    (d / name).write_text(svg.render(), encoding="utf-8")


def at(x, y, rot, inner, sx=1, sy=1):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({sx} {sy})">{inner}</g>'


def mirrored(svg_obj, sx, sy):
    """Copy of an Svg whose whole body is mirrored about its own box."""
    w, h = svg_obj.w, svg_obj.h
    out = Svg(w, h); out.defs = list(svg_obj.defs)
    out.add(f'<g transform="translate({w if sx < 0 else 0} {h if sy < 0 else 0}) scale({sx} {sy})">{"".join(svg_obj.body)}</g>')
    return out


# ============================================================ EWW CORNER (120x120, top-left)
def corner():
    s = Svg(120, 120)
    s.add(f'<rect x="2" y="2" width="26" height="26" fill="{KOHLE}" stroke="{BRONZE}" stroke-width="1.2"/>')
    s.add(f'<rect x="5.5" y="5.5" width="19" height="19" fill="none" stroke="{BRONZE}" stroke-width="0.4" opacity="0.8"/>')
    for i in range(24):
        a = math.radians(i * 15); r0, r1 = 2.4, (9 if i % 2 == 0 else 6)
        s.add(line(15 + r0 * math.cos(a), 15 + r0 * math.sin(a), 15 + r1 * math.cos(a), 15 + r1 * math.sin(a), PERG, 0.4))
    s.add(f'<circle cx="15" cy="15" r="2" fill="{MOND}"/>')
    for flip in (False, True):
        pts, d = scroll(33, 15, 40, 15, cw=True, w0=2.6, w1=0.3, turns=1.3)
        g = [f'<path d="{d}" fill="{PERG}" opacity="0.93"/>']
        g.append(path(poly([(33 + i * 3.6, 10.6) for i in range(12)]), BRONZE, 0.4, op=0.8))
        t2 = spiral(58, 7, 6, turns=1.1, cw=False, start=math.pi / 2)
        g.append(f'<path d="{taper(t2, 1.2, 0.25)}" fill="{PERG}" opacity="0.85"/>')
        g.append(at(44, 15, 34, oak_leaf(s, 21, 8, 3)))
        g.append(at(62, 15, 22, oak_leaf(s, 17, 6.5, 3)))
        g.append(at(76, 38, 80, acorn(s, 0.6)))
        g.append(f'<circle cx="{f(pts[-1][0])}" cy="{f(pts[-1][1])}" r="1" fill="{MOND}"/>')
        body = "".join(g)
        s.add(f'<g transform="matrix(0 1 1 0 0 0)">{body}</g>' if flip else body)
    return s


# ============================================================ CREST (cartouche that sits on the frame)
def crest(W=220, moon=True, flip=False):
    H = 50
    s = Svg(W, H)
    cx, cy = W / 2, H / 2
    b = []
    b.append(f'<path d="M0 {cy} L14 {cy-15} H{W-14} L{W} {cy} L{W-14} {cy+15} H14 Z" fill="{KOHLE}"/>')
    reach = W / 2 - 34
    for sgn in (-1, 1):
        x0 = cx + sgn * 28
        ln = reach - 22
        pts = [(x0 + sgn * i * ln / 16, cy + math.sin(i * 0.5) * 1.1) for i in range(17)]
        b.append(f'<path d="{taper(pts, 1.8, 0.4)}" fill="{PERG}" opacity="0.9"/>')
        sp = spiral(x0 + sgn * (ln + 2), cy + 9, 9, turns=1.2, cw=(sgn < 0))
        b.append(f'<path d="{taper(sp, 1.6, 0.3)}" fill="{PERG}" opacity="0.9"/>')
        rot = 0 if sgn > 0 else 180
        b.append(at(x0 + sgn * ln * 0.30, cy, rot - 32, oak_leaf(s, 17, 6.4, 3)))
        b.append(at(x0 + sgn * ln * 0.62, cy, rot + 32, oak_leaf(s, 15, 5.6, 3)))
        a, z = sorted((x0 + sgn * 8, x0 + sgn * (ln + 4)))
        b.append(beads(a, cy - 13.5, z, 5, 0.65, op=0.8)); b.append(beads(a, cy + 13.5, z, 5, 0.65, op=0.8))
    b.append(f'<path d="M{cx} {cy-19} L{cx+24} {cy} L{cx} {cy+19} L{cx-24} {cy} Z" fill="{KOHLE}" stroke="{BRONZE}" stroke-width="1.2"/>')
    b.append(f'<path d="M{cx} {cy-14.5} L{cx+18.5} {cy} L{cx} {cy+14.5} L{cx-18.5} {cy} Z" fill="none" stroke="{BRONZE}" stroke-width="0.4"/>')
    if moon:
        b.append(crescent(cx + 3, cy, 9.5, MOND, 0.5, "left"))
        b.append(f'<circle cx="{f(cx+7)}" cy="{f(cy-5)}" r="0.9" fill="{PERG}"/>')
    else:
        b.append(at(cx - 11, cy, 0, oak_leaf(s, 22, 7.5, 3)))
    s.add(f'<g transform="translate(0 {H}) scale(1 -1)">{"".join(b)}</g>' if flip else "".join(b))
    return s


# ============================================================ DIVIDER (280x22)
def divider(W=280):
    H = 22
    s = Svg(W, H); cx, cy = W / 2, H / 2
    for sgn in (-1, 1):
        far = cx + sgn * (W / 2 - 20)
        s.add(line(cx + sgn * 16, cy, far, cy, BRONZE, 0.7))
        for dy in (-3, 3):
            s.add(line(cx + sgn * 16, cy + dy, cx + sgn * (W / 2 - 40), cy + dy, BRONZE, 0.3, 0.7))
        a, z = sorted((cx + sgn * 22, cx + sgn * (W / 2 - 42)))
        s.add(beads(a, cy, z, 5.5, 0.7, op=0.9))
        s.add(at(far, cy, 0 if sgn > 0 else 180, oak_leaf(s, 15, 5.2, 2)))
    s.add(f'<circle cx="{cx}" cy="{cy}" r="9.5" fill="{KOHLE}" stroke="{BRONZE}" stroke-width="0.9"/>')
    s.add(crescent(cx + 1.5, cy, 6, MOND, 0.5, "left"))
    return s


# ============================================================ EMBLEMS (220x220): rune ring + sol / luna
def ring_frame(s, cx=110, cy=110):
    for r, w, op in ((104, 1.3, 1), (99, 0.4, 0.8), (76, 0.5, 0.8), (72, 0.9, 1)):
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BRONZE}" stroke-width="{w}" opacity="{op}"/>')
    for n in range(96):
        a = math.radians(n * 3.75); r1, r2 = 99, (95 if n % 4 else 93)
        s.add(line(cx + r1 * math.sin(a), cy - r1 * math.cos(a), cx + r2 * math.sin(a), cy - r2 * math.cos(a), BRONZE, 0.35, 0.8))
    s.add(rune_ring(cx, cy, 86, 14, PERG, 0.95))


def circle_d(cx, cy, r):
    return f"M{cx-r} {cy} A{r} {r} 0 1 0 {cx+r} {cy} A{r} {r} 0 1 0 {cx-r} {cy} Z"


def sol(s, cx=110, cy=110):
    for i in range(12):
        a = math.radians(i * 30)
        p = [(cx + (34 + k * 3.2) * math.sin(a), cy - (34 + k * 3.2) * math.cos(a)) for k in range(9)]
        s.add(f'<path d="{taper(p, 5.2, 0.5)}" fill="{PERG}" opacity="0.92"/>')
        s.add(line(cx + 34 * math.sin(a), cy - 34 * math.cos(a), cx + 58 * math.sin(a), cy - 58 * math.cos(a), KOHLE, 0.5))
    for i in range(12):
        a = math.radians(i * 30 + 15)
        p = []
        for k in range(20):
            r = 36 + k * 1.2; off = math.sin(k * 0.42) * 3.0 * (1 - k / 26)
            p.append((cx + r * math.sin(a) + off * math.cos(a), cy - r * math.cos(a) + off * math.sin(a)))
        s.add(f'<path d="{taper(p, 3.4, 0.3)}" fill="{PERG}" opacity="0.82"/>')
    disc = circle_d(cx, cy, 30)
    s.add(f'<path d="{disc}" fill="{KOHLE}" stroke="{PERG}" stroke-width="1"/>')
    s.add(hatch(s, disc, (cx - 30, cy - 30, cx + 30, cy + 30), 2.2, 35, PERG, 0.3, 0.55, cross=True))
    s.add(f'<circle cx="{cx}" cy="{cy}" r="20" fill="{KOHLE}" stroke="{BRONZE}" stroke-width="0.7"/>')
    for k in range(8):
        a = math.radians(k * 45)
        s.add(line(cx + 6 * math.cos(a), cy + 6 * math.sin(a), cx + 16 * math.cos(a), cy + 16 * math.sin(a), PERG, 0.4))
    s.add(f'<circle cx="{cx}" cy="{cy}" r="3.2" fill="{MOND}"/>')


def lit_path(idx, cx, cy, r):
    if idx == 4:
        return circle_d(cx, cy, r)
    p = idx / 8.0
    mirror = p > 0.5
    if mirror:
        p = 1 - p
    k = math.cos(2 * math.pi * p); rx = abs(k) * r; sw = 0 if k > 0 else 1
    if not mirror:
        return f"M{cx} {cy-r} A{r} {r} 0 0 1 {cx} {cy+r} A{f(rx)} {r} 0 0 {sw} {cx} {cy-r}Z"
    return f"M{cx} {cy-r} A{r} {r} 0 0 0 {cx} {cy+r} A{f(rx)} {r} 0 0 {1-sw} {cx} {cy-r}Z"


def luna(s, idx, cx=110, cy=110, r=52):
    disc = circle_d(cx, cy, r)
    s.add(f'<path d="{disc}" fill="{KOHLE}" stroke="{BRONZE}" stroke-width="1"/>')
    s.add(hatch(s, disc, (cx - r, cy - r, cx + r, cy + r), 2.4, 40, PERG, 0.3, 0.5, cross=True))
    if idx != 0:
        lp = lit_path(idx, cx, cy, r)
        s.add(f'<path d="{lp}" fill="{MOND}"/>')
        gcr = []
        for (dx, dy, cr) in ((-18, -14, 9), (10, -22, 6), (16, 6, 11), (-8, 16, 7), (-26, 8, 5), (2, -4, 4), (24, -10, 4)):
            gcr.append(f'<circle cx="{cx+dx}" cy="{cy+dy}" r="{cr}" fill="none" stroke="{NEBEL}" stroke-width="0.5" opacity="0.8"/>')
            gcr.append(f'<path d="M{cx+dx-cr*0.7:.2f} {cy+dy+cr*0.5:.2f} A{cr} {cr} 0 0 0 {cx+dx+cr*0.5:.2f} {cy+dy+cr*0.7:.2f}" fill="none" stroke="{NEBEL}" stroke-width="0.9" opacity="0.6"/>')
        cid = s.uid("m"); s.define(f'<clipPath id="{cid}"><path d="{lp}"/></clipPath>')
        s.add(f'<g clip-path="url(#{cid})">{"".join(gcr)}</g>')
        s.add(stipple(s, lp, (cx - r, cy - r, cx + r, cy + r), 260, 0.2, 0.5, NEBEL, 0.55, seed=idx + 3))
    s.add(f'<path d="{disc}" fill="none" stroke="{BRONZE}" stroke-width="1"/>')


# ============================================================ HOURGLASS (240x220)
def hourglass():
    s = Svg(240, 220); cx = 120
    glass_l = "M92 34 C92 78 118 98 120 112 C118 126 92 146 92 190"
    glass_r = "M148 34 C148 78 122 98 120 112 C122 126 148 146 148 190"
    bulb_top = "M92 34 C92 78 118 98 120 112 C122 98 148 78 148 34 Z"
    bulb_bot = "M92 190 C92 146 118 126 120 112 C122 126 148 146 148 190 Z"
    s.add(hatch(s, bulb_top, (90, 34, 150, 112), 2.6, 62, EFEU, 0.4, 0.55, cross=True))
    s.add(hatch(s, bulb_bot, (90, 112, 150, 190), 2.6, -62, EFEU, 0.4, 0.55, cross=True))
    s.add(path(glass_l, BRONZE, 1.3)); s.add(path(glass_r, BRONZE, 1.3))
    sand_top = "M100 60 C106 78 118 92 120 104 C122 92 134 78 140 60 Z"
    sand_bot = "M100 190 C104 168 112 158 120 152 C128 158 136 168 140 190 Z"
    s.add(f'<path d="{sand_top}" fill="{PERG}" opacity="0.22"/>')
    s.add(stipple(s, sand_top, (98, 58, 142, 106), 170, 0.25, 0.55, PERG, 0.7, seed=5))
    s.add(f'<path d="{sand_bot}" fill="{PERG}" opacity="0.30"/>')
    s.add(stipple(s, sand_bot, (98, 150, 142, 192), 230, 0.25, 0.6, MOND, 0.8, seed=9))
    s.add(line(120, 108, 120, 150, PERG, 0.5, 0.85)); s.add(line(120.8, 112, 120.8, 146, PERG, 0.3, 0.6))
    for y in (22, 190):
        s.add(f'<rect x="76" y="{y}" width="88" height="12" rx="1.5" fill="{KOHLE}" stroke="{BRONZE}" stroke-width="1.1"/>')
        s.add(f'<rect x="80" y="{y+3}" width="80" height="6" fill="none" stroke="{BRONZE}" stroke-width="0.35" opacity="0.8"/>')
        s.add(beads(84, y + 6, 156, 6, 0.7, op=0.9))
    for x in (80, 160):
        d = f"M{x} 34 C{x-4} 46 {x+4} 56 {x} 66 C{x-6} 84 {x+6} 98 {x} 112 C{x-6} 126 {x+6} 140 {x} 158 C{x+4} 168 {x-4} 178 {x} 190"
        s.add(path(d, BRONZE, 1.1))
    for sgn in (-1, 1):
        base = cx + sgn * 52
        for i, (dy, rot) in enumerate(((176, -120), (158, -100), (140, -80), (122, -62))):
            rr = rot if sgn > 0 else 180 - rot
            s.add(at(base + sgn * (2 + i * 1.5), dy + 28, rr, oak_leaf(s, 21 - i * 1.5, 7 - i * 0.4, 3)))
    return s


# ============================================================ WAYBAR: corner mark (30x30) + bead rail tile
def bar_corner():
    s = Svg(30, 30)
    s.add(f'<path d="M1.5 29 V1.5 H29" fill="none" stroke="{BRONZE}" stroke-width="1.1"/>')
    s.add(f'<path d="M5.2 29 V5.2 H29" fill="none" stroke="{BRONZE}" stroke-width="0.35" opacity="0.8"/>')
    s.add(f'<path d="M3 8.6 L8.6 3 L14.2 8.6 L8.6 14.2Z" fill="{KOHLE}" stroke="{BRONZE}" stroke-width="0.9"/>')
    s.add(f'<path d="M8.6 5.6 L11.6 8.6 L8.6 11.6 L5.6 8.6Z" fill="{MOND}"/>')
    # one swelling curl along the horizontal edge only: the bar is shorter than two stacked corners,
    # so vertical curls from the top and bottom pieces would collide mid-edge.
    pts, d = scroll(17, 3.4, 5, 3.6, cw=True, w0=1.5, w1=0.25, turns=1.15)
    s.add(f'<path d="{d}" fill="{PERG}" opacity="0.92"/>')
    return s


def bar_rail(top=True):
    s = Svg(12, 8)
    y = 3.4 if top else 4.6
    s.add(f'<circle cx="3" cy="{y}" r="1" fill="{PERG}" opacity="0.9"/>')
    s.add(line(5.8, y, 9.8, y, BRONZE, 0.55, 0.9))
    return s


# ============================================================ ROFI banners (PNG rendered at 2x)
def rofi_header(W=456):
    H = 64
    s = Svg(W, H)
    s.add(f'<rect width="{W}" height="{H}" fill="{KOHLE}"/>')
    inner = crest(W=W - 80, moon=True)
    s.add(f'<g transform="translate(40 4)">{"".join(inner.body)}</g>'); s.defs += inner.defs
    cs = corner()
    for sx, x in ((1, 0), (-1, W)):
        s.add(f'<g transform="translate({x} 0) scale({0.36*sx} 0.36)">{"".join(cs.body)}</g>')
    s.defs += cs.defs
    s.add(line(0, 1, W, 1, BRONZE, 1.4)); s.add(line(0, H - 1, W, H - 1, BRONZE, 0.5, 0.7))
    return s


def rofi_footer(W=456):
    H = 40
    s = Svg(W, H)
    s.add(f'<rect width="{W}" height="{H}" fill="{KOHLE}"/>')
    dv = divider(W - 70)
    s.add(f'<g transform="translate(35 9)">{"".join(dv.body)}</g>'); s.defs += dv.defs
    cs = corner()
    for sx, x in ((1, 0), (-1, W)):
        s.add(f'<g transform="translate({x} {H}) scale({0.36*sx} -0.36)">{"".join(cs.body)}</g>')
    s.defs += cs.defs
    s.add(line(0, H - 1, W, H - 1, BRONZE, 1.4))
    return s


def rofi_moon():
    s = Svg(24, 24)
    s.add(crescent(13, 12, 9, MOND, 0.5, "left"))
    return s


if __name__ == "__main__":
    c = corner(); save(EWW, "corner-tl.svg", c)
    save(EWW, "corner-tr.svg", mirrored(c, -1, 1)); save(EWW, "corner-bl.svg", mirrored(c, 1, -1)); save(EWW, "corner-br.svg", mirrored(c, -1, -1))
    save(EWW, "crest-top.svg", crest(moon=True)); save(EWW, "crest-bottom.svg", crest(moon=False, flip=True))
    save(EWW, "divider.svg", divider())
    for i in range(8):
        e = Svg(220, 220); ring_frame(e); luna(e, i); save(EWW, f"emblem-luna-{i}.svg", e)
    e = Svg(220, 220); ring_frame(e); sol(e); save(EWW, "emblem-sol.svg", e)
    save(EWW, "hourglass.svg", hourglass())
    bc = bar_corner(); save(BAR, "bar-corner-tl.svg", bc)
    save(BAR, "bar-corner-tr.svg", mirrored(bc, -1, 1)); save(BAR, "bar-corner-bl.svg", mirrored(bc, 1, -1)); save(BAR, "bar-corner-br.svg", mirrored(bc, -1, -1))
    save(BAR, "bar-rail-top.svg", bar_rail(True)); save(BAR, "bar-rail-bottom.svg", bar_rail(False))
    for name, sv in (("header", rofi_header()), ("footer", rofi_footer()), ("moon", rofi_moon())):
        tmp = ROFI / f"{name}.svg"; save(ROFI, f"{name}.svg", sv)
        subprocess.run(["rsvg-convert", "-z", "2", str(tmp), "-o", str(ROFI / f"{name}.png")], check=True)
        tmp.unlink()
    print("engravings written")
