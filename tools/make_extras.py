#!/usr/bin/env python3
"""Companion assets in the banner's style.

    python3 tools/make_extras.py --stack "Kotlin,Java,Android,Jetpack Compose,Python,Bash,Linux,Docker,Git"

Writes assets/stack.svg (1200x64 strip) and avatar.png (460x460, owl face from
the same artwork grid; upload it by hand in GitHub settings).
Needs Pillow and Google Chrome (for the PNG).
"""
import argparse
import subprocess
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

import make_banner as mb

HERE = Path(__file__).resolve().parent
GOLD, BG = mb.GOLD, mb.BG


def stack_svg(items):
    w, h = 1000, 60
    items = [i.upper() for i in items]
    # widths in 0.6em monospace at 15px + padding, spread evenly over the strip
    sizes = [len(i) * 9 + 26 for i in items]
    gap = (w - 64 - sum(sizes)) / max(1, len(items) - 1)
    x = 32.0
    cells = []
    for label, s in zip(items, sizes):
        cells.append(f'<rect class="q" x="{x:.1f}" y="26" width="8" height="8"/>'
                     f'<text x="{x + 18:.1f}" y="35">{escape(label)}</text>')
        x += s + gap
    k = 12
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Stack: {escape(', '.join(items))}">
<style>text{{font-family:{mb.MONO};font-size:15px;fill:#E6E6E6;letter-spacing:.04em}}.q{{fill:none;stroke:{GOLD};stroke-width:1.6}}.k{{fill:none;stroke:#6A6A6A;stroke-width:1.5}}</style>
<rect width="{w}" height="{h}" rx="10" fill="{BG}"/>
<path class="k" d="M10 {10 + k}V10H{10 + k}M{w - 10 - k} 10H{w - 10}V{10 + k}M10 {h - 10 - k}V{h - 10}H{10 + k}M{w - 10 - k} {h - 10}H{w - 10}V{h - 10 - k}"/>
{"".join(cells)}
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="#242424"/>
</svg>
"""


def avatar_svg():
    ox, oy, g = mb.sample(Image.open(HERE / "owl_source.webp"))
    size = 460
    cx, cy, half = 990, 372, 150          # source square around the head
    k = size / (2 * half)
    paths = {t[0]: [] for t in mb.TONES}
    for r, row in enumerate(g):
        for c, v in enumerate(row):
            x = mb.SX0 + ox + c * mb.PITCH
            y = mb.SY0 + oy + r * mb.PITCH
            if not (cx - half <= x < cx + half - mb.PITCH and cy - half <= y < cy + half - mb.PITCH):
                continue
            for cls, lo, _ in mb.TONES:
                if v >= lo:
                    w = mb.BOX[cls]
                    px = (x - cx + half + (mb.PITCH - w) / 2) * k
                    py = (y - cy + half + (mb.PITCH - w) / 2) * k
                    paths[cls].append(f"M{px:.1f} {py:.1f}h{w * k:.1f}v{w * k:.1f}h-{w * k:.1f}z")
                    break
    sw = {"b": 2.6, "m": 2.1, "d": 1.7}
    col = {"b": "#F2F2F2", "m": "#A0A0A0", "d": "#555"}
    body = "".join(f'<path d="{"".join(p)}" fill="none" stroke="{col[c]}" stroke-width="{sw[c] * k:.1f}" '
                   f'stroke-linejoin="round"/>' for c, p in paths.items() if p)
    gold = []
    for ex, ey in mb.EYES:
        x, y = (ex - cx + half) * k, (ey - cy + half) * k
        gold.append(f'<path d="M{x - 15 * k:.1f} {y - 6 * k:.1f}Q{x:.1f} {y + 12 * k:.1f} {x + 15 * k:.1f} {y - 6 * k:.1f}"/>')
    bx = (mb.BEAK[0] - cx + half) * k
    gold.append(f'<path d="M{bx:.1f} {(mb.BEAK[1] - cy + half) * k:.1f}V{(mb.BEAK[2] - cy + half) * k:.1f}" stroke-width="{4.8 * k:.1f}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}">'
            f'<defs><pattern id="d" width="{13 * k:.2f}" height="{13 * k:.2f}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{6.5 * k:.2f}" cy="{6.5 * k:.2f}" r="1.2" fill="#242424"/></pattern></defs>'
            f'<rect width="{size}" height="{size}" fill="{BG}"/><rect width="{size}" height="{size}" fill="url(#d)"/>'
            f'{body}<g fill="none" stroke="{GOLD}" stroke-width="{3.6 * k:.1f}" stroke-linecap="round">{"".join(gold)}</g></svg>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stack", required=True)
    a = ap.parse_args()
    root = HERE.parent
    (root / "assets" / "stack.svg").write_text(stack_svg([s.strip() for s in a.stack.split(",")]), encoding="utf-8")
    with tempfile.TemporaryDirectory() as td:
        svg = Path(td) / "avatar.svg"
        svg.write_text(avatar_svg())
        subprocess.run([mb.CHROME if hasattr(mb, "CHROME") else
                        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                        "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=460,460",
                        f"--screenshot={root / 'avatar.png'}", svg.as_uri()], check=True, capture_output=True, timeout=60)
    print(root / "assets" / "stack.svg", root / "avatar.png")


if __name__ == "__main__":
    main()
