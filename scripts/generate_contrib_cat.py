#!/usr/bin/env python3
"""Generate animated contribution grid: nyankyuto (cat-whale) walks the grid eating cells.
Data: public GitHub contributions calendar for nyanpoketto-kujira.
Outputs assets/contrib-cat.svg (light) and assets/contrib-cat-dark.svg (dark)."""
import re, urllib.request, pathlib

USER = "nyanpoketto-kujira"
URL = f"https://github.com/users/{USER}/contributions"
html = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode()
cells = {}
for m in re.finditer(r'id="contribution-day-component-(\d+)-(\d+)" data-level="(\d+)"', html):
    row, col, level = int(m.group(1)), int(m.group(2)), int(m.group(3))
    cells[(col, row)] = level
assert len(cells) > 300, f"contribution cells too few: {len(cells)}"
cols = max(c for c, r in cells) + 1
rows = 7
CELL, GAP, PAD_X, PAD_Y = 12, 3, 32, 34
W = PAD_X * 2 + cols * (CELL + GAP) - GAP
H = PAD_Y + rows * (CELL + GAP) - GAP + 26
DUR = 26.0  # seconds per loop

def center(c, r):
    return PAD_X + c * (CELL + GAP) + CELL / 2, PAD_Y + r * (CELL + GAP) + CELL / 2

# serpentine order: row by row, alternate direction
order = []
for r in range(rows):
    cs = range(cols) if r % 2 == 0 else range(cols - 1, -1, -1)
    for c in cs:
        if (c, r) in cells:
            order.append((c, r))
eat_t = {cell: (i + 0.5) / len(order) for i, cell in enumerate(order)}

# motion path through row centers
pts = []
for r in range(rows):
    y = center(0, r)[1]
    x0, x1 = center(0, r)[0], center(cols - 1, r)[0]
    if r % 2 == 0:
        pts += [(x0, y), (x1, y)]
    else:
        pts += [(x1, y), (x0, y)]
path = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)

CAT = """
<g transform="translate(38,40)">
  <animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}"/>
  <g>
    <animateTransform attributeName="transform" type="translate" values="0,0;0,-3;0,0" dur="0.45s" repeatCount="indefinite"/>
    <!-- whale tail -->
    <path d="M-13,2 Q-22,-6 -24,-13 Q-17,-12 -15,-7 Q-12,-13 -7,-14 Q-9,-6 -7,0 Z" fill="#8b7cf6"/>
    <!-- body -->
    <ellipse cx="0" cy="0" rx="14" ry="11" fill="#c4b5fd" stroke="#16130e" stroke-width="2"/>
    <!-- ears -->
    <path d="M-10,-8 L-12,-17 L-4,-11 Z" fill="#c4b5fd" stroke="#16130e" stroke-width="2" stroke-linejoin="round"/>
    <path d="M6,-10 L10,-18 L13,-9 Z" fill="#c4b5fd" stroke="#16130e" stroke-width="2" stroke-linejoin="round"/>
    <path d="M-9.5,-10 L-10.5,-14.5 L-6,-11.5 Z" fill="#fda4af"/>
    <path d="M8,-11.5 L10,-15.5 L11.5,-10.5 Z" fill="#fda4af"/>
    <!-- face -->
    <circle cx="3" cy="-2" r="1.8" fill="#16130e"/>
    <circle cx="10" cy="-2" r="1.8" fill="#16130e"/>
    <path d="M5.5,2 Q7,3.5 8.5,2" fill="none" stroke="#16130e" stroke-width="1.6" stroke-linecap="round"/>
    <circle cx="0" cy="2" r="2.6" fill="#fda4af" opacity="0.8"/>
    <circle cx="12.5" cy="2" r="2.6" fill="#fda4af" opacity="0.8"/>
    <!-- crown -->
    <path d="M-2,-13 L0,-19 L3,-14.5 L6,-20 L8,-13 Z" fill="#fde68a" stroke="#16130e" stroke-width="1.6" stroke-linejoin="round"/>
  </g>
</g>"""

def build(dark):
    if dark:
        bg, border, text = "#161b22", "#30363d", "#e6edf3"
        levels = ["#21262d", "#5c2e35", "#a63d50", "#f0654a", "#ffb59d"]
        eaten = "0.18"
    else:
        bg, border, text = "#fff6ec", "#16130e", "#16130e"
        levels = ["#f3e2d3", "#ffd9c4", "#ffb59d", "#ff8a75", "#c73e54"]
        eaten = "0.22"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="nyankyuto walks nyanpo\'s contribution graph">']
    out.append(f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="14" fill="{bg}" stroke="{border}" stroke-width="3"/>')
    # top strip
    strip = ["#ff8a75", "#fda4af", "#fde68a", "#ffc9a3", "#c4b5fd"]
    sw = (W - 4) / len(strip)
    for i, col in enumerate(strip):
        out.append(f'<rect x="{2+i*sw:.0f}" y="2" width="{sw:.0f}" height="7" fill="{col}"/>')
    for (c, r), level in sorted(cells.items()):
        x = PAD_X + c * (CELL + GAP); y = PAD_Y + r * (CELL + GAP)
        t = eat_t[(c, r)]
        if level == 0:
            out.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{levels[0]}"/>')
        else:
            t0 = max(t - 0.004, 0.001); t1 = min(t + 0.004, 0.999)
            out.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{levels[level]}">'
                f'<animate attributeName="opacity" values="1;1;{eaten};{eaten}" keyTimes="0;{t0:.4f};{t1:.4f};1" dur="{DUR}s" repeatCount="indefinite"/>'
                f'</rect>')
    out.append(CAT.format(dur=DUR, path=path))
    out.append(f'<text x="{PAD_X}" y="{H-8}" font-family="\'Segoe UI\',Helvetica,Arial,sans-serif" font-size="13" fill="{text}" opacity="0.75">nyankyuto lagi makan grafik kontribusi nyanpo</text>')
    out.append('</svg>')
    return "\n".join(out)

root = pathlib.Path(__file__).resolve().parent.parent
(root / "assets" / "contrib-cat.svg").write_text(build(False))
(root / "assets" / "contrib-cat-dark.svg").write_text(build(True))
print(f"cells={len(cells)} cols={cols} size={W}x{H}")
