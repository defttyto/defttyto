#!/usr/bin/env python3
"""Generate assets/banner.svg (1200x760 profile card) from the owl artwork tools/owl_source.webp.

    python3 tools/make_banner.py --name "Daniil Kuznetsov" --role "software engineer" --user defttyto

Top band: the owl, name and role. Below it: what I do, about, now building, stack
(texts in INFO below).

The artwork is sampled on its own glyph grid and rebuilt as SVG text rows
(. : o 0 in three tones) — left wing, right wing and body are separate groups,
so the wings can "breathe". Eyes and beak are vector gold, so the owl can blink.
Pure SVG + CSS: no JS, no external fonts or images; honours prefers-reduced-motion.
Needs Pillow.
"""
import argparse
import random
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

HERE = Path(__file__).resolve().parent
W, H = 1200, 760
BAND = 300                                # owl band height; the info sections sit below it
GOLD = "#C9A86A"
BG = "#0A0A0A"
MONO = "ui-monospace,'SF Mono','JetBrains Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"

# source owl region and its placement in the banner
SX0, SY0, SX1, SY1 = 286, 108, 1666, 652
K = 0.5                                   # source px -> banner px
BX0, BY0 = 170, 16
PITCH = 13                                # glyph pitch of the artwork, source px
CELL = PITCH * K                          # 6.5 banner px
SPLIT_L, SPLIT_R = 884, 1096              # source x: left wing | body | right wing
PIVOT_L, PIVOT_R = (884, 300), (1096, 300)
EYES = ((951, 359), (1031, 359))         # source centres of the gold eye arcs
BEAK = (989, 404, 428)                    # source x, y top, y bottom

# things in the artwork that are not the owl: crosses and captions (source boxes)
MASKS = [(0, 0, 420, 150), (1540, 370, 2000, 560), (0, 590, 480, 750)] + [
    (x - 20, y - 20, x + 20, y + 20) for x, y in
    ((662, 170), (1042, 131), (1042, 173), (1487, 432), (623, 568), (1218, 568), (1177, 236),
     (515, 480), (1436, 508), (245, 473), (1736, 272))]

TONES = (("b", 0.56, ""), ("m", 0.30, ""), ("d", 0.11, ""))   # class, from value, glyphs


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def bx(x):
    return BX0 + (x - SX0) * K


def by(y):
    return BY0 + (y - SY0) * K


def sample(img):
    """Mean luminance per artwork glyph cell; gold and masked pixels count as black."""
    rgb = img.convert("RGB")
    px = rgb.load()
    lum = Image.new("L", rgb.size)
    lp = lum.load()
    for y in range(SY0, SY1):
        for x in range(SX0, SX1):
            r, g, b = px[x, y]
            gold = r - b > 45 and r > 90
            lp[x, y] = 0 if gold else (r * 299 + g * 587 + b * 114) // 1000
    for x0, y0, x1, y1 in MASKS:
        lum.paste(0, (max(x0, 0), max(y0, 0), x1, y1))

    def grid(ox, oy):
        cols, rows = (SX1 - SX0 - ox) // PITCH, (SY1 - SY0 - oy) // PITCH
        out = []
        for r in range(rows):
            line = []
            for c in range(cols):
                x0, y0 = SX0 + ox + c * PITCH, SY0 + oy + r * PITCH
                box = lum.crop((x0, y0, x0 + PITCH, y0 + PITCH))
                line.append(sum(box.get_flattened_data()) / (PITCH * PITCH * 255))
            out.append(line)
        return out

    # lock onto the artwork's own grid: the phase with the most contrast wins
    best = None
    for ox in range(0, PITCH, 2):
        for oy in range(0, PITCH, 2):
            g = grid(ox, oy)
            vals = [v for row in g for v in row]
            m = sum(vals) / len(vals)
            var = sum((v - m) ** 2 for v in vals)
            if best is None or var > best[0]:
                best = (var, ox, oy, g)
    _, ox, oy, g = best
    peak = sorted(v for row in g for v in row)[-40]
    return ox, oy, [[v / peak for v in row] for row in g]


BOX = {"b": 8.6, "m": 8.2, "d": 7.4}         # box side per tone, source px


def glyph_rows(ox, oy, g, part):
    """part: 'l' | 'c' | 'r' -> {tone: path data}; coordinates in source px, relative to (SX0, SY0)."""
    out = {t[0]: [] for t in TONES}
    for r, row in enumerate(g):
        last = {t[0]: None for t in TONES}
        for c, v in enumerate(row):
            sx = SX0 + ox + c * PITCH + PITCH / 2
            p = "l" if sx < SPLIT_L else "r" if sx > SPLIT_R else "c"
            if p != part:
                continue
            for cls, lo, _ in TONES:
                if v >= lo:
                    w = BOX[cls]
                    x = ox + c * PITCH + (PITCH - w) / 2
                    if last[cls] is None:
                        out[cls].append(f"M{f(x)} {f(oy + r * PITCH + (PITCH - w) / 2)}")
                    else:
                        out[cls].append(f"m{(c - last[cls]) * PITCH} 0")
                    out[cls].append(f"h{w}v{w}h-{w}z")
                    last[cls] = c
                    break
    return {k: "".join(v) for k, v in out.items()}


def text_group(rows):
    return (f'<g transform="translate({BX0} {BY0}) scale({K})">'
            + "".join(f'<path class="{cls}" d="{d}"/>' for cls, d in rows.items() if d) + "</g>")


# ------------------------------------------------------------------ decoration

def sparkles(rng):
    pts = [(78, 108, 1), (40, 230, 0), (120, 236, 0), (330, 64, 0), (258, 240, 1), (311, 284, 0),
           (521, 46, 0), (609, 284, 0), (744, 216, 0), (718, 254, 1), (868, 136, 0),
           (1150, 70, 0), (1012, 262, 1)]
    out = []
    for x, y, gold in pts:
        s = rng.choice((4, 5, 6.5))
        out.append(f'<path class="s{" g" if gold else ""}" style="animation-delay:{-rng.uniform(0, 6):.1f}s;'
                   f'animation-duration:{rng.uniform(4, 7):.1f}s" d="M{f(x - s)} {y}h{f(2 * s)}M{x} {f(y - s)}v{f(2 * s)}"/>')
    return "".join(out)


def particles(rng):
    out = []
    for i in range(10):
        x, y = rng.uniform(190, 860), rng.uniform(20, 280)
        dur = rng.uniform(26, 38)
        w = rng.choice((2.4, 3, 3.6))
        out.append(f'<g transform="translate({f(x)} {f(y)})"><rect class="p{" pg" if i % 4 == 1 else ""}" '
                   f'x="{-w / 2}" y="{-w / 2}" width="{w}" height="{w}" '
                   f'style="animation-duration:{dur:.1f}s;animation-delay:{-rng.uniform(0, dur):.1f}s"/></g>')
    return "".join(out)


def gold_face():
    out = []
    for sx, sy in EYES:
        x, y = bx(sx), by(sy)
        out.append(f'<g class="eye" style="transform-origin:{f(x)}px {f(y)}px">'
                   f'<path d="M{f(x - 7.5)} {f(y - 3)}Q{f(x)} {f(y + 6)} {f(x + 7.5)} {f(y - 3)}"/></g>')
    x = bx(BEAK[0])
    out.append(f'<path d="M{f(x)} {f(by(BEAK[1]))}V{f(by(BEAK[2]))}" stroke-width="2.4"/>')
    return f'<g class="gd">{"".join(out)}</g>'


INFO = {
    "do": [("BACKEND", "Java 21 · Spring Boot · Kafka · Postgres"),
           ("ANDROID", "Kotlin & Java · services · hardening"),
           ("REVERSE", "APKs, system services, firmware"),
           ("TOOLING", "CLI, Python, bots, fast search index"),
           ("AI AGENTS", "LLM agents working as one team")],
    "about": ["Software end to end: backend, Android",
              "and the tooling around them. I take",
              "systems apart to see how they work —",
              "and then make them do more."],
    "now": ("cryptogate", ["crypto buying service on Binance testnet", "Spring Boot · PostgreSQL · Redis · Kafka"]),
    "stack": ["Java", "Spring Boot", "Kotlin", "Android", "Python", "PostgreSQL", "Kafka", "Docker", "Linux"],
}


def head(x, y, label):
    return (f'<rect class="q" x="{x}" y="{y - 10}" width="8" height="8"/>'
            f'<text class="h" x="{x + 18}" y="{y}">{escape(label)}</text>')


def info():
    out = [f'<path class="rule" d="M52 {BAND + 8}H{W - 52}"/>']
    y = BAND + 52
    out.append(head(52, y, "WHAT I DO"))
    for i, (k, v) in enumerate(INFO["do"]):
        yy = y + 40 + i * 33
        out.append(f'<text class="lk" x="52" y="{yy}">{escape(k)}</text><text class="tx" x="196" y="{yy}">{escape(v)}</text>')
    xr = 712
    out.append(head(xr, y, "ABOUT"))
    for i, line in enumerate(INFO["about"]):
        out.append(f'<text class="tx" x="{xr}" y="{y + 40 + i * 28}">{escape(line)}</text>')
    yn = y + 40 + len(INFO["about"]) * 28 + 26
    out.append(head(xr, yn, "NOW BUILDING"))
    name, lines = INFO["now"]
    out.append(f'<text class="lk" x="{xr}" y="{yn + 40}">{escape(name.upper())}</text>')
    for i, line in enumerate(lines):
        out.append(f'<text class="tx" x="{xr}" y="{yn + 68 + i * 28}">{escape(line)}</text>')
    ys = H - 112
    out.append(head(52, ys, "STACK"))
    items = [i.upper() for i in INFO["stack"]]
    sizes = [len(i) * 10.2 + 22 for i in items]
    gap = (W - 104 - sum(sizes)) / (len(items) - 1)
    x = 52.0
    for label, s in zip(items, sizes):
        out.append(f'<rect class="q f" x="{x:.1f}" y="{ys + 30}" width="8" height="8"/>'
                   f'<text class="st" x="{x + 16:.1f}" y="{ys + 39}">{escape(label)}</text>')
        x += s + gap
    return "".join(out)


def typed(text, x0, y, adv, cls, t0, dt):
    return "".join(
        f'<text class="{cls}" x="{f(x0 + i * adv + adv / 2)}" y="{y}" style="animation-delay:{t0 + i * dt:.2f}s">{escape(ch)}</text>'
        for i, ch in enumerate(text) if ch != " ")


def build(name, role, user, parts):
    name, role = name.upper(), role.upper()
    x0, avail = 914, 226
    adv1 = min(15.0, avail / len(name))
    adv2 = min(15.0, avail / len(role))
    fs1, fs2 = round(adv1 / 0.6), round(adv2 / 0.6)
    t0, dt1, pause, dt2 = 0.7, 0.08, 0.4, 0.08
    n1, n2 = len(name), len(role)
    t2 = t0 + n1 * dt1 + pause
    y0, y1, y2 = 170, 198, 228
    pl, pr = (bx(PIVOT_L[0]), by(PIVOT_L[1])), (bx(PIVOT_R[0]), by(PIVOT_R[1]))
    css = f"""
text{{font-family:{MONO}}}
.d,.m,.b{{fill:none;stroke-linejoin:round}}.b{{stroke:#F2F2F2;stroke-width:2.6}}.m{{stroke:#A0A0A0;stroke-width:2.1}}.d{{stroke:#555;stroke-width:1.7}}
.wl{{transform-origin:{f(pl[0])}px {f(pl[1])}px;animation:wl 7s ease-in-out infinite}}
.wr{{transform-origin:{f(pr[0])}px {f(pr[1])}px;animation:wr 7s ease-in-out infinite}}
@keyframes wl{{50%{{transform:rotate(2.2deg) scale(1.015)}}}}
@keyframes wr{{50%{{transform:rotate(-2.2deg) scale(1.015)}}}}
.gd{{fill:none;stroke:{GOLD};stroke-width:1.8;stroke-linecap:round}}
.eye{{animation:blink 5s infinite}}
@keyframes blink{{0%,93%,97.5%,100%{{transform:scaleY(1)}}95%{{transform:scaleY(.1)}}}}
.s{{stroke:#BDBDBD;stroke-width:1.1;animation:tw 5s ease-in-out infinite}}.s.g{{stroke:{GOLD}}}
@keyframes tw{{50%{{opacity:.25}}}}
.p{{fill:none;stroke:#BDBDBD;stroke-opacity:.6;stroke-width:1;animation:fall 30s linear infinite}}.pg{{stroke:{GOLD};stroke-opacity:.9}}
@keyframes fall{{0%{{transform:translate(0,-330px) rotate(0)}}25%{{transform:translate(8px,-165px) rotate(45deg)}}50%{{transform:translate(-4px,0) rotate(90deg)}}75%{{transform:translate(7px,165px) rotate(135deg)}}100%{{transform:translate(0,330px) rotate(180deg)}}}}
.lb{{fill:#7A7A7A;font-size:13px}}
.rule{{stroke:#262626;stroke-width:1;stroke-dasharray:2 5}}
.q{{fill:none;stroke:{GOLD};stroke-width:1.6}}.q.f{{fill:{GOLD};fill-opacity:.18}}
.h{{fill:{GOLD};font-size:14px;letter-spacing:.18em}}
.lk{{fill:#F2F2F2;font-size:16px;font-weight:600;letter-spacing:.06em}}
.tx{{fill:#A8A8A8;font-size:18px}}
.st{{fill:#E6E6E6;font-size:17px;letter-spacing:.02em}}
.n,.r{{text-anchor:middle;animation:t 1ms backwards}}
.n{{fill:#F2F2F2;font-size:{fs1}px}}.r{{fill:{GOLD};font-size:{fs2}px}}
@keyframes t{{from,to{{opacity:0}}}}
.k{{stroke:#6A6A6A;stroke-width:1.5;fill:none}}
.bl{{animation:bl 1.06s step-end infinite}}
@keyframes bl{{50%{{opacity:0}}}}
.c1{{opacity:0;animation:c1m {n1 * dt1:.2f}s steps({n1},start) {t0}s both,c1v {t2:.2f}s linear forwards}}
@keyframes c1m{{to{{transform:translateX({f(n1 * adv1)}px)}}}}
@keyframes c1v{{0%,99%{{opacity:1}}100%{{opacity:0}}}}
.c2{{transform:translateX({f(n2 * adv2 + 5)}px);animation:c2m {n2 * dt2:.2f}s steps({n2},start) {t2:.2f}s both,c2v {t2:.2f}s}}
@keyframes c2m{{from{{transform:translateX(5px)}}to{{transform:translateX({f(n2 * adv2 + 5)}px)}}}}
@keyframes c2v{{from,to{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""
    k = 22
    corners = (f'<path class="k" d="M24 {24 + k}V24H{24 + k}M{W - 24 - k} 24H{W - 24}V{24 + k}'
               f'M24 {H - 24 - k}V{H - 24}H{24 + k}M{W - 24 - k} {H - 24}H{W - 24}V{H - 24 - k}"/>')
    rng = random.Random(5)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(name)} — {escape(role)}">
<title>{escape(name)} — {escape(role)}</title>
<style>{css}</style>
<defs>
<clipPath id="band"><rect width="{W}" height="{BAND}"/></clipPath>
<clipPath id="card"><rect width="{W}" height="{H}" rx="12"/></clipPath>
<pattern id="dots" width="13" height="13" patternUnits="userSpaceOnUse"><circle cx="6.5" cy="6.5" r=".8" fill="#242424"/></pattern>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect width="{W}" height="{H}" fill="url(#dots)"/>
{sparkles(rng)}
<g clip-path="url(#band)">{particles(rng)}</g>
<g class="wl">{text_group(parts["l"])}</g>
<g class="wr">{text_group(parts["r"])}</g>
{text_group(parts["c"])}
{gold_face()}
{corners}
<text class="lb" x="52" y="48">github.com/{escape(user)}</text>
{info()}
<text class="lb" x="52" y="{H - 38}">{{ code · build · improve }}</text>
<text class="lb" x="{W - 52}" y="{H - 38}" text-anchor="end">// since 2003</text>
<text class="lb" x="{x0}" y="{y0}" style="font-size:14px;fill:#A8A8A8">$ whoami</text>
{typed(name, x0, y1, adv1, "n", t0, dt1)}
{typed(role, x0, y2, adv2, "r", t2, dt2)}
<g class="bl"><rect class="c1" x="{x0 + 2}" y="{y1 - fs1 * 0.8:.1f}" width="2.5" height="{fs1 * 0.95:.1f}" fill="{GOLD}"/></g>
<g class="bl"><rect class="c2" x="{x0 + 2}" y="{y2 - fs2 * 0.8:.1f}" width="3" height="{fs2 * 0.95:.1f}" fill="{GOLD}"/></g>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="none" stroke="#242424"/>
</svg>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--role", required=True)
    ap.add_argument("--user", required=True)
    ap.add_argument("--src", default=str(HERE / "owl_source.webp"))
    ap.add_argument("--out", default=str(HERE.parent / "assets" / "banner.svg"))
    a = ap.parse_args()
    ox, oy, g = sample(Image.open(a.src))
    parts = {p: glyph_rows(ox, oy, g, p) for p in "lcr"}
    svg = build(a.name, a.role, a.user, parts)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print(f"{out}  {len(svg.encode()) / 1024:.1f} KB  grid phase {ox},{oy}")


if __name__ == "__main__":
    main()
