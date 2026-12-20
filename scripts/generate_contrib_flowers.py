#!/usr/bin/env python3
"""Generate animated contribution garden: contribution cells bloom as big flowers,
empty days are pale swaying sprouts so the garden never looks barren.
Data: public GitHub contributions calendar for nyanpoketto-kujira (real levels only;
grass/sparkles are decoration, never fake contribution flowers).
Outputs assets/contrib-flowers.svg (light) and assets/contrib-flowers-dark.svg (dark)."""
import math, re, urllib.request, pathlib

USER = "nyanpoketto-kujira"
html = urllib.request.urlopen(urllib.request.Request(
    f"https://github.com/users/{USER}/contributions",
    headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode()
cells = {}
for m in re.finditer(r'id="contribution-day-component-(\d+)-(\d+)" data-level="(\d+)"', html):
    cells[(int(m.group(2)), int(m.group(1)))] = int(m.group(3))
assert len(cells) > 300, f"contribution cells too few: {len(cells)}"
cols, rows = max(c for c, r in cells) + 1, 7
CELL, GAP, PAD_X, PAD_Y = 16, 4, 34, 46  # padding cukup: bunga tepi + overshoot animasi 1.18 tidak kepotong frame
W = PAD_X * 2 + cols * (CELL + GAP) - GAP
H = PAD_Y + rows * (CELL + GAP) - GAP + 48
DUR = 14.0

def hash01(c, r, salt=0):
    """Deterministic pseudo-random in [0,1) per cell, stable across regenerations."""
    x = (c * 374761393 + r * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    x = ((x ^ (x >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((x ^ (x >> 16)) & 0xFFFF) / 65535.0

def flower_def(level, palette, inner, stem):
    """One reusable flower per level: bigger, layered petals, butter centre, stem+leaf.
    Level stays readable: petal count 5..8, radius and colour depth grow with level."""
    petals = 4 + level
    pr = 3.4 + level * 0.95          # petal reach capped: level 4 flower ~29px across, overlaps neighbours gently, shape stays intact
    pw = 2.7 + level * 0.72          # petal width
    color = palette[level]
    p = [f'<g id="f{level}">']
    # stem + leaf behind petals
    p.append(f'<path d="M0 2 Q1.5 8 0.5 13" stroke="{stem}" stroke-width="1.8" fill="none" stroke-linecap="round"/>')
    p.append(f'<path d="M0.8 9 Q6 6.5 7.5 10.5 Q3.5 12.5 0.8 9Z" fill="{stem}" opacity="0.85"/>')
    for i in range(petals):
        a = 360.0 * i / petals
        p.append(f'<ellipse cx="0" cy="{-pr:.1f}" rx="{pw:.1f}" ry="{pr:.1f}" fill="{color}" '
                 f'transform="rotate({a:.0f})" opacity="0.95"/>')
    if level >= 2:  # inner petal layer, lighter, offset half-step
        for i in range(petals):
            a = 360.0 * i / petals + 180.0 / petals
            p.append(f'<ellipse cx="0" cy="{-pr*0.55:.1f}" rx="{pw*0.62:.1f}" ry="{pr*0.58:.1f}" '
                     f'fill="{inner[level]}" transform="rotate({a:.0f})" opacity="0.9"/>')
    p.append(f'<circle r="{2.6+level*0.7:.1f}" fill="#fde68a" stroke="#b45309" stroke-width="0.9"/>')
    p.append(f'<circle cx="{-0.9-level*0.2:.1f}" cy="{-0.9-level*0.2:.1f}" r="{0.8+level*0.22:.1f}" fill="#fff7d6"/>')
    p.append('</g>')
    return "".join(p)

def grass_def(variant, greens):
    """Grass tuft for empty days: 4-5 blades, clearly not a flower."""
    blades = []
    specs = [(-5.5, 9, -3.5), (-2.8, 12, -1.2), (0, 13.5, 0.6), (2.8, 11, 2.0), (5.5, 8.5, 3.8)]
    if variant == 1:
        specs = [(-4.5, 10.5, -2.6), (-1.4, 13, -0.4), (1.6, 12, 1.2), (4.8, 9.5, 3.2)]
    elif variant == 2:
        specs = [(-6, 8, -4.2), (-3, 11, -1.8), (0.4, 12.5, 0.2), (3.4, 10, 2.4), (6, 7.5, 4.4)]
    for i, (x, h, lean) in enumerate(specs):
        col = greens[i % len(greens)]
        blades.append(f'<path d="M{x} 0 Q{x+lean*0.4:.1f} {-h*0.6:.1f} {x+lean:.1f} {-h:.1f} '
                      f'Q{x+lean*0.2+1.1:.1f} {-h*0.45:.1f} {x+1.6:.1f} 0Z" fill="{col}"/>')
    return f'<g id="g{variant}">' + "".join(blades) + '</g>'

def build(dark):
    if dark:
        bg, border, text = "#161b22", "#30363d", "#e6edf3"
        palette = ["#3a4a3a", "#e0566e", "#f0654a", "#ff8a75", "#ffb59d"]
        inner = ["", "#fda4af", "#ffb59d", "#ffc9a3", "#fde68a"]
        greens = ["#4a4a55", "#5a5560", "#6b5f6a"]  # tunas pucat keabu-plum, bukan rumput hijau
        stem = "#7a8a72"  # hijau hanya sisa tipis di tangkai
        grad = ("#241a26", "#161b22")      # gradasi plum/rose sangat lembut ke card bg
        soil = "#2a2130"
        spark = "#fde68a"
    else:
        bg, border, text = "#fff6ec", "#16130e", "#16130e"
        palette = ["#b7d3a8", "#ff8a75", "#f0654a", "#e0566e", "#c73e54"]
        inner = ["", "#ffc9a3", "#ffb59d", "#fda4af", "#fda4af"]
        greens = ["#d8c9b8", "#e3cfc0", "#cdbfae"]  # tunas krem-pink pucat, hijau nyaris hilang
        stem = "#9aa87e"  # hijau hanya sisa tipis di tangkai
        grad = ("#fff6ec", "#ffe9d6")      # cream ke peach pucat
        soil = "#f7e3cc"
        spark = "#f59e0b"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="nyanpo\'s contribution garden blooming">']
    out.append('<defs>'
               f'<linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">'
               f'<stop offset="0" stop-color="{grad[0]}"/><stop offset="1" stop-color="{grad[1]}"/></linearGradient>'
               + "".join(flower_def(l, palette, inner, stem) for l in range(1, 5))
               + "".join(grass_def(v, greens) for v in range(3))
               + f'<path id="spark" d="M0 -3.4 L0.9 -0.9 L3.4 0 L0.9 0.9 L0 3.4 L-0.9 0.9 L-3.4 0 L-0.9 -0.9Z" fill="{spark}"/>'
               + '</defs>')
    out.append(f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="14" fill="url(#ground)" stroke="{border}" stroke-width="3"/>')
    strip = ["#ff8a75", "#fda4af", "#fde68a", "#ffc9a3", "#c4b5fd"]
    sw = (W - 4) / len(strip)
    for i, col in enumerate(strip):
        out.append(f'<rect x="{2+i*sw:.0f}" y="2" width="{sw:.0f}" height="7" fill="{col}"/>')
    # soft soil rows behind the grid (decoration only)
    for r in range(rows):
        cy = PAD_Y + r * (CELL + GAP) + CELL / 2
        out.append(f'<rect x="{PAD_X-8}" y="{cy+3}" width="{W-PAD_X*2+16}" height="9" rx="4.5" fill="{soil}" opacity="0.55"/>')
    # decorative sparkles scattered between cells (clearly decoration, not contributions)
    for c in range(cols):
        for r in range(rows):
            if hash01(c, r, 7) < 0.16:
                sx = PAD_X + c * (CELL + GAP) + hash01(c, r, 8) * CELL
                sy = PAD_Y + r * (CELL + GAP) + hash01(c, r, 9) * CELL
                begin = hash01(c, r, 10) * 4
                out.append(f'<use href="#spark" transform="translate({sx:.0f},{sy:.0f}) scale({0.55+hash01(c,r,11)*0.5:.2f})" opacity="0.5">'
                           f'<animate attributeName="opacity" values="0.12;0.65;0.12" dur="3.8s" begin="{begin:.2f}s" repeatCount="indefinite"/></use>')
    # grass first (empty days), then flowers on top
    for (c, r), level in sorted(cells.items()):
        if level != 0:
            continue
        cx = PAD_X + c * (CELL + GAP) + CELL / 2
        cy = PAD_Y + r * (CELL + GAP) + CELL / 2 + 7
        variant = int(hash01(c, r, 1) * 3) % 3
        scale = 0.85 + hash01(c, r, 2) * 0.4
        sway = 3 + hash01(c, r, 3) * 3
        dur = 3.2 + hash01(c, r, 4) * 1.8
        begin = -hash01(c, r, 5) * dur
        out.append(f'<g transform="translate({cx:.0f},{cy:.0f}) scale({scale:.2f})"><g>'
                   f'<animateTransform attributeName="transform" type="rotate" '
                   f'values="{-sway:.1f};{sway:.1f};{-sway:.1f}" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/>'
                   f'<use href="#g{variant}"/></g></g>')
    # z-order: biggest flowers first, smaller on top, so overlaps never destroy a shape
    for (c, r), level in sorted((kv for kv in cells.items() if kv[1] > 0),
                                key=lambda kv: (-kv[1], kv[0][1], kv[0][0])):
        cx = PAD_X + c * (CELL + GAP) + CELL / 2
        cy = PAD_Y + r * (CELL + GAP) + CELL / 2
        begin = (c / cols) * (DUR * 0.62) + r * 0.12
        out.append(f'<g transform="translate({cx:.0f},{cy:.0f})"><g>'
                   f'<animateTransform attributeName="transform" type="scale" '
                   f'values="0;0;1.18;1;1;0.85;0" keyTimes="0;{begin/DUR:.3f};{min((begin+0.9)/DUR,0.97):.3f};'
                   f'{min((begin+1.4)/DUR,0.98):.3f};0.93;0.985;1" dur="{DUR}s" repeatCount="indefinite"/>'
                   f'<use href="#f{level}"/></g></g>')
    out.append(f'<text x="{PAD_X}" y="{H-10}" font-family="\'Segoe UI\',Helvetica,Arial,sans-serif" font-size="14" fill="{text}" opacity="0.8">'
               f'taman kontribusi nyanpo, mekar satu-satu · bunga = kontribusi (makin besar makin banyak) · tunas pucat = hari kosong</text>')
    out.append('</svg>')
    return "\n".join(out)

root = pathlib.Path(__file__).resolve().parent.parent
(root / "assets" / "contrib-flowers.svg").write_text(build(False))
(root / "assets" / "contrib-flowers-dark.svg").write_text(build(True))
blooms = sum(1 for v in cells.values() if v > 0)
print(f"cells={len(cells)} cols={cols} blooms={blooms} grass={len(cells)-blooms} size={W}x{H}")
