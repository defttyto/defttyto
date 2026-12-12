#!/usr/bin/env python3
"""Three avatar variants (460x460 PNG) in the banner's style -> avatars/.

  1 face   — owl facial disc close-up, large boxes
  2 eyes   — only the gold eyes and beak on the dot grid
  3 mono   — DK monogram built from boxes, one gold box
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

import make_banner as mb

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "avatars"
S = 460
GOLD, BG = mb.GOLD, mb.BG
COL = {"b": "#F2F2F2", "m": "#A0A0A0", "d": "#4A4A4A"}


def frame(body, pitch=20):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}">'
            f'<defs><pattern id="d" width="{pitch}" height="{pitch}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{pitch / 2}" cy="{pitch / 2}" r="1.3" fill="#262626"/></pattern></defs>'
            f'<rect width="{S}" height="{S}" fill="{BG}"/><rect width="{S}" height="{S}" fill="url(#d)"/>{body}</svg>')


def boxes(cells, size, stroke):
    """cells: [(x, y, tone)] in px, top-left of the box."""
    out = {}
    for x, y, t in cells:
        out.setdefault(t, []).append(f"M{x:.1f} {y:.1f}h{size}v{size}h-{size}z")
    return "".join(f'<path d="{"".join(p)}" fill="none" stroke="{COL[t]}" stroke-width="{stroke}" '
                   f'stroke-linejoin="round"/>' for t, p in out.items())


def eyes_beak(cx, cy, k, w):
    g = []
    for ex, ey in mb.EYES:
        x, y = S / 2 + (ex - cx) * k, S / 2 + (ey - cy) * k
        g.append(f'<path d="M{x - 15 * k:.1f} {y - 6 * k:.1f}Q{x:.1f} {y + 12 * k:.1f} {x + 15 * k:.1f} {y - 6 * k:.1f}"/>')
    bx = S / 2 + (mb.BEAK[0] - cx) * k
    g.append(f'<path d="M{bx:.1f} {S / 2 + (mb.BEAK[1] - cy) * k:.1f}V{S / 2 + (mb.BEAK[2] - cy) * k:.1f}" '
             f'stroke-width="{w * 1.3:.1f}"/>')
    return f'<g fill="none" stroke="{GOLD}" stroke-width="{w:.1f}" stroke-linecap="round">{"".join(g)}</g>'


def face():
    ox, oy, g = mb.sample(Image.open(HERE / "owl_source.webp"))
    cx, cy, half = 990, 380, 132                       # square around the facial disc
    k = S / (2 * half)
    cells = []
    for r, row in enumerate(g):
        for c, v in enumerate(row):
            x = mb.SX0 + ox + c * mb.PITCH
            y = mb.SY0 + oy + r * mb.PITCH
            if abs(x + mb.PITCH / 2 - cx) > half or abs(y + mb.PITCH / 2 - cy) > half:
                continue
            for t, lo, _ in mb.TONES:
                if v >= lo and t != "d":
                    w = 9.0
                    cells.append((S / 2 + (x - cx + (mb.PITCH - w) / 2) * k,
                                  S / 2 + (y - cy + (mb.PITCH - w) / 2) * k, t))
                    break
    return frame(boxes(cells, round(9 * k, 1), round(2.4 * k, 1)) + eyes_beak(cx, cy, k, 3.4 * k), pitch=round(13 * k, 2))


def eyes():
    k = 2.5
    cx, cy = 991, 384
    plus = "".join(f'<path d="M{x - s} {y}h{2 * s}M{x} {y - s}v{2 * s}" stroke="{c}" stroke-width="2"/>'
                   for x, y, s, c in ((118, 132, 9, "#8A8A8A"), (340, 336, 7, GOLD), (338, 118, 6, "#5A5A5A")))
    return frame(plus + eyes_beak(cx, cy, k, 9))


DK = ["######..##...##",
      "##...##.##..##.",
      "##...##.##.##..",
      "##...##.####...",
      "##...##.##.##..",
      "##...##.##..##.",
      "######..##...##"]


def mono():
    pitch, w = 24, 17
    cols, rows = len(DK[0]), len(DK)
    x0 = (S - cols * pitch) / 2 + (pitch - w) / 2
    y0 = (S - rows * pitch) / 2 + (pitch - w) / 2
    cells = [(x0 + c * pitch, y0 + r * pitch, "b") for r, line in enumerate(DK)
             for c, ch in enumerate(line) if ch == "#"]
    dim = [(x0 + c * pitch, y0 + r * pitch, "d") for r in (-2, rows + 1) for c in range(cols)]
    gold = (f'<path d="M{x0 + cols * pitch + 2:.1f} {y0 + (rows - 1) * pitch:.1f}h{w}v{w}h-{w}z" '
            f'fill="{GOLD}" stroke="{GOLD}" stroke-width="3" stroke-linejoin="round"/>')
    return frame(boxes(cells + dim, w, 3.4) + gold, pitch=pitch)


def main():
    OUT.mkdir(exist_ok=True)
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    with tempfile.TemporaryDirectory() as td:
        for name, fn in (("1-face", face), ("2-eyes", eyes), ("3-mono", mono)):
            svg = Path(td) / f"{name}.svg"
            svg.write_text(fn())
            subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={S},{S}",
                            f"--screenshot={OUT / f'avatar-{name}.png'}", svg.as_uri()],
                           check=True, capture_output=True, timeout=60)
    # contact sheet with GitHub's circular crop, for review
    sheet = Image.new("RGB", (3 * S + 4 * 30, S + 60), (13, 17, 23))
    mask = Image.new("L", (S, S), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(mask).ellipse((0, 0, S - 1, S - 1), fill=255)
    for i, name in enumerate(("1-face", "2-eyes", "3-mono")):
        sheet.paste(Image.open(OUT / f"avatar-{name}.png").convert("RGB"), (30 + i * (S + 30), 30), mask)
    sheet.save(OUT / "_compare.png")
    print(OUT)


if __name__ == "__main__":
    main()
