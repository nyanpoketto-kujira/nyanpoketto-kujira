#!/usr/bin/env python3
"""Generate assets/nyankyuto-visitor.svg.

Minimalist vector nyankyuto holding a plaque with the real visitor count
inside it. The count comes from the same komarev counter the profile has
always used (username nyanpoketto-kujira), so the tally is never reset.
A 1x1 copy of that badge stays in the README so profile views keep
counting; this script reads the current total and writes it into the
plaque. Run by .github/workflows/contrib-flowers.yml every 12 hours.
"""
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "nyankyuto-visitor.svg"
BADGE = (
    "https://komarev.com/ghpvc/?username=nyanpoketto-kujira"
    "&label=pengunjung&color=fda4af&style=flat-square"
)

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" width="240" height="272" viewBox="0 0 240 272" role="img" aria-label="nyankyuto memegang papan angka pengunjung: {count}">
  <!-- whale tail -->
  <path d="M168 196 C196 188 210 168 212 144 C226 166 222 190 204 202 C220 204 232 214 234 228 C214 232 196 224 184 212 C178 220 168 224 160 220 C162 210 164 202 168 196 Z" fill="#7c5cd6"/>
  <!-- cat ears -->
  <path d="M76 52 L66 14 L104 32 Z" fill="#7c5cd6"/>
  <path d="M164 52 L174 14 L136 32 Z" fill="#7c5cd6"/>
  <path d="M79 42 L74 24 L94 34 Z" fill="#fda4af"/>
  <path d="M161 42 L166 24 L146 34 Z" fill="#fda4af"/>
  <!-- hair -->
  <circle cx="120" cy="82" r="56" fill="#7c5cd6"/>
  <rect x="64" y="82" width="18" height="62" rx="9" fill="#7c5cd6"/>
  <rect x="158" y="82" width="18" height="62" rx="9" fill="#7c5cd6"/>
  <!-- face -->
  <circle cx="120" cy="92" r="42" fill="#fff1e6"/>
  <path d="M78 88 A42 42 0 0 1 162 88 L162 78 A42 42 0 0 0 78 78 Z" fill="#7c5cd6"/>
  <!-- eyes, blush, mouth -->
  <circle cx="104" cy="98" r="4.5" fill="#3b2a63"/>
  <circle cx="136" cy="98" r="4.5" fill="#3b2a63"/>
  <ellipse cx="92" cy="110" rx="8" ry="4.5" fill="#fda4af"/>
  <ellipse cx="148" cy="110" rx="8" ry="4.5" fill="#fda4af"/>
  <path d="M114 112 q3 4 6 0 q3 4 6 0" fill="none" stroke="#3b2a63" stroke-width="3" stroke-linecap="round"/>
  <!-- dress -->
  <path d="M96 140 L144 140 L158 196 L82 196 Z" fill="#7c5cd6"/>
  <path d="M108 140 L120 154 L132 140 L126 134 L120 140 L114 134 Z" fill="#fff6ec"/>
  <circle cx="120" cy="152" r="5" fill="#fda4af"/>
  <!-- arms to the plaque -->
  <path d="M98 150 C78 162 64 178 58 196" fill="none" stroke="#7c5cd6" stroke-width="15" stroke-linecap="round"/>
  <path d="M142 150 C162 162 176 178 182 196" fill="none" stroke="#7c5cd6" stroke-width="15" stroke-linecap="round"/>
  <!-- plaque with the count inside -->
  <rect x="42" y="186" width="156" height="74" rx="14" fill="#fff6ec" stroke="#3b2a63" stroke-width="4"/>
  <path d="M42 200 a14 14 0 0 1 14-14 h128 a14 14 0 0 1 14 14 v6 H42 Z" fill="#fda4af"/>
  <text x="120" y="222" text-anchor="middle" font-family="Verdana, Geneva, sans-serif" font-size="12" letter-spacing="3" fill="#b04a63">pengunjung</text>
  <text x="120" y="250" text-anchor="middle" font-family="Verdana, Geneva, sans-serif" font-size="30" font-weight="bold" fill="#3b2a63">{count}</text>
  <!-- hands gripping the plaque -->
  <circle cx="46" cy="214" r="11" fill="#fff1e6" stroke="#3b2a63" stroke-width="3.5"/>
  <circle cx="194" cy="214" r="11" fill="#fff1e6" stroke="#3b2a63" stroke-width="3.5"/>
</svg>
"""


def fetch_count() -> str:
    req = urllib.request.Request(BADGE, headers={"User-Agent": "nyanpo-profile"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        svg = resp.read().decode("utf-8", "replace")
    numbers = re.findall(r">\s*([\d,]+)\s*<", svg)
    if not numbers:
        raise ValueError("count not found in komarev badge")
    return numbers[-1].replace(",", "")


def existing_count() -> str:
    if OUT.exists():
        m = re.search(r"angka pengunjung: ([\d,]+)", OUT.read_text())
        if m:
            return m.group(1).replace(",", "")
    return "0"


def main() -> None:
    try:
        count = fetch_count()
    except Exception as exc:  # keep last known count rather than blanking it
        count = existing_count()
        print(f"fetch failed ({exc}); keeping count {count}")
    OUT.write_text(TEMPLATE.format(count=count))
    print(f"wrote {OUT} count={count}")


if __name__ == "__main__":
    main()
