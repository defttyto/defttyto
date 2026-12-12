#!/usr/bin/env python3
"""Contact badges in the card's style -> assets/c-*.svg (one <img> each, wrapped in a link in README).

    python3 tools/make_contacts.py
Edit CONTACTS below. Height 44, black card, gold square, grey label, white value.
"""
from pathlib import Path
from xml.sax.saxutils import escape

import make_banner as mb

OUT = Path(__file__).resolve().parent.parent / "assets"
CONTACTS = [
    ("c-telegram", "TELEGRAM", "@dexnot", False),
    ("c-email", "EMAIL", "danilkuz79@gmail.com", False),
    ("c-hire", "STATUS", "OPEN TO WORK", True),
]
H, FS, CW = 44, 14, 8.4          # height, font size, monospace advance at 14px


def badge(label, value, gold):
    lw, vw = len(label) * CW * 0.9 + len(label) * 1.6, len(value) * CW
    w = round(18 + 8 + 12 + lw + 14 + vw + 18)
    xv = 18 + 8 + 12 + lw + 14
    vcol = mb.GOLD if gold else "#F2F2F2"
    sq = f'fill="{mb.GOLD}" fill-opacity=".9"' if gold else f'fill="none" stroke="{mb.GOLD}" stroke-width="1.6"'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" viewBox="0 0 {w} {H}" role="img" aria-label="{escape(label.title())}: {escape(value)}">
<style>text{{font-family:{mb.MONO}}}</style>
<rect x=".5" y=".5" width="{w - 1}" height="{H - 1}" rx="8" fill="{mb.BG}" stroke="#2A2A2A"/>
<rect x="18" y="{H / 2 - 4}" width="8" height="8" {sq}/>
<text x="38" y="{H / 2 + 4.5}" font-size="{FS * 0.9:.1f}" fill="#7A7A7A" letter-spacing="1.6">{escape(label)}</text>
<text x="{xv:.1f}" y="{H / 2 + 5}" font-size="{FS}" fill="{vcol}">{escape(value)}</text>
</svg>
"""


def main():
    OUT.mkdir(exist_ok=True)
    for name, label, value, gold in CONTACTS:
        (OUT / f"{name}.svg").write_text(badge(label, value, gold), encoding="utf-8")
        print(OUT / f"{name}.svg")


if __name__ == "__main__":
    main()
