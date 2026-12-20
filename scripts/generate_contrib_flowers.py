#!/usr/bin/env python3
"""Generate animated contribution garden: cells bloom as flowers, staggered left to right.
Data: public GitHub contributions calendar for nyanpoketto-kujira.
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
CELL, GAP, PAD_X, PAD_Y = 16, 4, 22, 36
W = PAD_X * 2 + cols * (CELL + GAP) - GAP
H = PAD_Y + rows * (CELL + GAP) - GAP + 30
DUR = 14.0

def flower(cx, cy, level, palette, begin):
    if level == 0:
        return (f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="{palette[0]}">'
                f'<animate attributeName="opacity" values="0.35;0.9;0.35" dur="3.5s" begin="{begin:.2f}s" repeatCount="indefinite"/></circle>')
    petals = 4 + level  # 5..8 petals
    pr = 3.2 + level * 1.15          # petal distance
    pw = 2.6 + level * 0.75          # petal width
    color = palette[level]
    parts = [f'<g transform="translate({cx},{cy})">',
             f'<g><animateTransform attributeName="transform" type="scale" '
             f'values="0;0;1.18;1;1;0.85;0" keyTimes="0;{begin/DUR:.3f};{min((begin+0.9)/DUR,0.97):.3f};'
             f'{min((begin+1.4)/DUR,0.98):.3f};0.93;0.985;1" dur="{DUR}s" repeatCount="indefinite"/>']
    for i in range(petals):
        a = 360.0 * i / petals
        parts.append(f'<ellipse cx="0" cy="{-pr:.1f}" rx="{pw:.1f}" ry="{pr:.1f}" fill="{color}" '
                     f'transform="rotate({a:.0f})" opacity="0.92"/>')
    parts.append(f'<circle r="{2.0+level*0.55:.1f}" fill="#fde68a" stroke="#16130e" stroke-width="0.8"/>')
    parts.append('</g></g>')
    return "".join(parts)

def build(dark):
    if dark:
        bg, border, text = "#161b22", "#30363d", "#e6edf3"
        palette = ["#3a4a3a", "#a63d50", "#e0566e", "#f0654a", "#ffb59d"]
        ground = "#21262d"
    else:
        bg, border, text = "#fff6ec", "#16130e", "#16130e"
        palette = ["#b7d3a8", "#ffc9a3", "#ffb59d", "#ff8a75", "#c73e54"]
        ground = "#f3e2d3"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="nyanpo\'s contribution garden blooming">']
    out.append(f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="14" fill="{bg}" stroke="{border}" stroke-width="3"/>')
    strip = ["#ff8a75", "#fda4af", "#fde68a", "#ffc9a3", "#c4b5fd"]
    sw = (W - 4) / len(strip)
    for i, col in enumerate(strip):
        out.append(f'<rect x="{2+i*sw:.0f}" y="2" width="{sw:.0f}" height="7" fill="{col}"/>')
    for (c, r), level in sorted(cells.items()):
        cx = PAD_X + c * (CELL + GAP) + CELL / 2
        cy = PAD_Y + r * (CELL + GAP) + CELL / 2
        out.append(f'<rect x="{cx-CELL/2}" y="{cy-CELL/2}" width="{CELL}" height="{CELL}" rx="4" fill="{ground}"/>')
        begin = (c / cols) * (DUR * 0.62) + r * 0.12
        out.append(flower(cx, cy, level, palette, begin))
    out.append(f'<text x="{PAD_X}" y="{H-9}" font-family="\'Segoe UI\',Helvetica,Arial,sans-serif" font-size="14" fill="{text}" opacity="0.75">taman kontribusi nyanpo, mekar satu-satu</text>')
    out.append('</svg>')
    return "\n".join(out)

root = pathlib.Path(__file__).resolve().parent.parent
(root / "assets" / "contrib-flowers.svg").write_text(build(False))
(root / "assets" / "contrib-flowers-dark.svg").write_text(build(True))
print(f"cells={len(cells)} cols={cols} size={W}x{H}")
