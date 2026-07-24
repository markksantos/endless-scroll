#!/usr/bin/env python3
"""Generate an infinitely-scrolling, seamlessly-tiling SVG artwork.

Every layer is a tile of height H drawn twice and translated by -H over its own
duration, so the loop is invisible. Content is built to be periodic in y with
period H (harmonics of 2*pi*y/H only), which is what keeps the seam silent.
"""
import math
import random

W, H = 900, 1200
random.seed(7)


def esc(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- meanders
def meander(cx, harmonics, step=8):
    """Vertical thread through the tile. Periodic in H -> joins itself."""
    pts = []
    y = 0
    while y <= H:
        x = cx + sum(a * math.sin(2 * math.pi * k * y / H + p) for k, a, p in harmonics)
        pts.append((x, y))
        y += step
    d = f"M {esc(pts[0][0])} 0"
    for i in range(1, len(pts) - 1, 2):
        (cxp, cyp), (xp, yp) = pts[i], pts[i + 1]
        d += f" Q {esc(cxp)} {esc(cyp)} {esc(xp)} {esc(yp)}"
    return d


THREADS = [
    dict(cx=250, col="#7ad7ff", w=1.6, halo=9, op=0.85,
         harm=[(1, 120, 0.4), (2, 46, 2.1), (3, 18, 4.4)]),
    dict(cx=520, col="#b39bff", w=1.2, halo=7, op=0.7,
         harm=[(1, 95, 3.0), (2, 60, 0.7), (3, 22, 1.9)]),
    dict(cx=700, col="#ffb47a", w=0.9, halo=5, op=0.55,
         harm=[(1, 140, 1.7), (2, 34, 5.0), (3, 12, 2.6)]),
]

thread_defs, thread_body, motes = [], [], []
for i, t in enumerate(THREADS):
    pid = f"thread{i}"
    thread_defs.append(f'<path id="{pid}" d="{meander(t["cx"], t["harm"])}"/>')
    thread_body.append(
        f'<use href="#{pid}" fill="none" stroke="{t["col"]}" stroke-width="{t["halo"]}" '
        f'opacity="{t["op"] * 0.22:.3f}" filter="url(#soft)"/>'
        f'<use href="#{pid}" fill="none" stroke="{t["col"]}" stroke-width="{t["w"]}" '
        f'opacity="{t["op"]}"/>'
    )
    for m in range(5):
        dur = random.uniform(26, 44)
        r = random.uniform(1.6, 3.2)
        motes.append(
            f'<circle r="{esc(r)}" fill="{t["col"]}" opacity="0.9">'
            f'<animateMotion dur="{esc(dur)}s" repeatCount="indefinite" '
            f'begin="-{esc(dur * m / 5)}s"><mpath href="#{pid}"/></animateMotion>'
            f'<animate attributeName="opacity" values="0;0.95;0.95;0" '
            f'dur="{esc(dur)}s" repeatCount="indefinite" begin="-{esc(dur * m / 5)}s"/>'
            f"</circle>"
        )

# ---------------------------------------------------------------- contours
contours = []
SPACING = 40  # divides H
for k in range(H // SPACING):
    y0 = k * SPACING
    phase = 2 * math.pi * y0 / H
    amp = 13 + 9 * math.sin(phase * 1)
    amp2 = 5 + 4 * math.cos(phase * 2)
    pts = []
    for x in range(0, W + 1, 12):
        y = (y0
             + amp * math.sin(2 * math.pi * x / 450 + phase * 3)
             + amp2 * math.sin(2 * math.pi * x / 150 + phase * 5))
        pts.append(f"{esc(x)} {esc(y)}")
    op = 0.05 + 0.09 * (0.5 + 0.5 * math.sin(phase * 2 + 1.0))
    contours.append(
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="#6fa8dc" '
        f'stroke-width="0.8" opacity="{op:.3f}"/>'
    )

# ---------------------------------------------------------------- dust
dust = []
for _ in range(300):
    x, y = random.uniform(0, W), random.uniform(0, H)
    r = random.uniform(0.4, 1.9)
    o = random.uniform(0.12, 0.68)
    dust.append(f'<circle cx="{esc(x)}" cy="{esc(y)}" r="{esc(r)}" '
                f'fill="#d8ecff" opacity="{o:.2f}"/>')

# ---------------------------------------------------------------- constellations
const = []
M = 70  # keep clusters off the seam so no edge is cut mid-figure
for _ in range(6):
    ox, oy = random.uniform(M, W - M), random.uniform(M, H - M)
    n = random.randint(4, 7)
    nodes = []
    for _ in range(n):
        nodes.append((ox + random.uniform(-58, 58), oy + random.uniform(-52, 52)))
    for a in range(len(nodes)):
        b = min(((i, math.dist(nodes[a], nodes[i])) for i in range(len(nodes)) if i != a),
                key=lambda p: p[1])[0]
        const.append(
            f'<line x1="{esc(nodes[a][0])}" y1="{esc(nodes[a][1])}" '
            f'x2="{esc(nodes[b][0])}" y2="{esc(nodes[b][1])}" '
            f'stroke="#ffd9a0" stroke-width="0.5" opacity="0.28"/>'
        )
    for nx, ny in nodes:
        const.append(f'<circle cx="{esc(nx)}" cy="{esc(ny)}" r="1.7" fill="#ffe0b0" '
                     f'opacity="0.85"/>')
        const.append(f'<circle cx="{esc(nx)}" cy="{esc(ny)}" r="5" fill="#ffc978" '
                     f'opacity="0.10" filter="url(#soft)"/>')

# ---------------------------------------------------------------- foreground rings
rings = []
for _ in range(7):
    cx, cy = random.uniform(0, W), random.uniform(0, H)
    r = random.uniform(55, 175)
    rings.append(f'<circle cx="{esc(cx)}" cy="{esc(cy)}" r="{esc(r)}" fill="none" '
                 f'stroke="#8fb6ff" stroke-width="0.7" opacity="0.07"/>')
    rings.append(f'<circle cx="{esc(cx)}" cy="{esc(cy)}" r="{esc(r * 0.62)}" fill="none" '
                 f'stroke="#c9a6ff" stroke-width="0.5" opacity="0.05"/>')

LAYERS = [
    ("dust", 150, "\n".join(dust)),
    ("contour", 84, "\n".join(contours)),
    ("const", 62, "\n".join(const)),
    ("thread", 46, "\n".join(thread_body) + "\n" + "\n".join(motes)),
    ("ring", 30, "\n".join(rings)),
]

tiles = "\n".join(thread_defs) + "\n"
tiles += "\n".join(f'<g id="tile-{n}">\n{c}\n</g>' for n, _, c in LAYERS)
css = "\n".join(f".{n} {{ animation: scroll {d}s linear infinite; }}" for n, d, _ in LAYERS)
body = "\n".join(
    f'<g class="lyr {n}"><use href="#tile-{n}"/>'
    f'<use href="#tile-{n}" transform="translate(0,{H})"/></g>'
    for n, _, _ in LAYERS
)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     viewBox="0 0 {W} {H}" width="100%" height="100%"
     preserveAspectRatio="xMidYMid slice">
  <title>Endless Scroll</title>
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0.3" y2="1">
      <stop offset="0%" stop-color="#080b18"/>
      <stop offset="45%" stop-color="#0b1226"/>
      <stop offset="100%" stop-color="#06080f"/>
    </linearGradient>
    <radialGradient id="bloom" cx="0.5" cy="0.42" r="0.75">
      <stop offset="0%" stop-color="#2a3f7a" stop-opacity="0.35"/>
      <stop offset="60%" stop-color="#141c3a" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="vig" cx="0.5" cy="0.5" r="0.72">
      <stop offset="55%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.62"/>
    </radialGradient>
    <linearGradient id="fadeGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#000"/>
      <stop offset="9%" stop-color="#fff"/>
      <stop offset="91%" stop-color="#fff"/>
      <stop offset="100%" stop-color="#000"/>
    </linearGradient>
    <mask id="fade">
      <rect x="0" y="0" width="{W}" height="{H}" fill="url(#fadeGrad)"/>
    </mask>
    <filter id="soft" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="4"/>
    </filter>

{tiles}

    <style>
      @keyframes scroll {{ from {{ transform: translateY(0); }}
                           to   {{ transform: translateY(-{H}px); }} }}
      @keyframes breathe {{ 0%,100% {{ opacity: 0.55; }} 50% {{ opacity: 0.9; }} }}
      .lyr  {{ will-change: transform; }}
      .glow {{ animation: breathe 14s ease-in-out infinite; }}
      #tile-thread use {{ fill: none; stroke-linecap: round; }}
{css}
      @media (prefers-reduced-motion: reduce) {{ .lyr {{ animation: none; }} }}
    </style>
  </defs>

  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <rect class="glow" width="{W}" height="{H}" fill="url(#bloom)"/>
  <g mask="url(#fade)">
{body}
  </g>
  <rect width="{W}" height="{H}" fill="url(#vig)"/>
</svg>
"""

out = "/Users/markksantos/Desktop/endless-scroll/endless-scroll.svg"
with open(out, "w") as f:
    f.write(svg)
print(out, len(svg), "bytes")
