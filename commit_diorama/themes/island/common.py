"""Shared pieces of the island themes: the smooth season model, trees, particles and the rock slab."""
import datetime
import math
import os
import random
import sys

from ...engine import faces, H, height, mix, OX, OY, ramp, shade, tag, U, V
from ...data import leveler


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ---------- projection (scalable, so the archipelago can shrink the board) ----------

VIEW = {}


def setview(scale=1.0, ox=OX, oy=OY):
    VIEW.update(ox=ox, oy=oy, s=scale, u=(U[0] * scale, U[1] * scale), v=(V[0] * scale, V[1] * scale))


setview()


def P(i, j, z=0.0):
    u, v = VIEW["u"], VIEW["v"]
    return VIEW["ox"] + i * u[0] + j * v[0], VIEW["oy"] + i * u[1] + j * v[1] - z * VIEW["s"]


def poly(pts, fill, extra=""):
    return f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}Z" fill="{fill}"{extra}/>'


def circ(x, y, r, fill, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{fill}"{extra}/>'


def block(a, b, c, d, z0, z1, colors, extra="", top_extra=""):
    """Box over weeks a..b, weekdays c..d, heights z0..z1; only the three visible faces."""
    top, left, right = colors
    return (poly([P(a, d, z0), P(b, d, z0), P(b, d, z1), P(a, d, z1)], left, extra) +
            poly([P(b, c, z0), P(b, d, z0), P(b, d, z1), P(b, c, z1)], right, extra) +
            poly([P(a, c, z1), P(b, c, z1), P(b, d, z1), P(a, d, z1)], top, extra + top_extra))


# ---------- the season model: everything follows the day of the year, smoothly ----------

SNOW, SNOW_L, SNOW_R = "#f6f9fc", "#e3ebf3", "#cfdbe7"
GROUND = [(0.02, "#aca47f"), (0.17, "#a8a679"), (0.23, "#a1b574"), (0.29, "#a5d687"), (0.40, "#86c86a"),
          (0.50, "#6ebd5d"), (0.61, "#98c25c"), (0.71, "#cdb756"), (0.78, "#d99d4a"), (0.85, "#bb885b"), (0.93, "#aa9e7d")]
LEAF = [(0.19, "#cdd97e"), (0.27, "#a8d86b"), (0.35, "#7dc35a"), (0.46, "#509d47"), (0.62, "#58903f"), (0.70, "#8ca340")]
AUTUMN = ["#f4cd4d", "#efa13d", "#e06a35", "#c04731"]
PINE = [(0.05, "#2d5b4b"), (0.50, "#2f7a4d")]
BLOSSOM = ["#f7b5cd", "#fbd3e1", "#f29aba"]
FLOWER = ["#f87171", "#fbbf24", "#f9a8d4", "#ffffff", "#a78bfa"]


def smooth(e0, e1, x):
    f = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return f * f * (3 - 2 * f)


def interp(keys, t, cyclic=False):
    """Colour at t from (t, colour) keys, eased between keys; cyclic keys wrap around New Year."""
    if cyclic:
        keys = [(keys[-1][0] - 1, keys[-1][1])] + keys + [(keys[0][0] + 1, keys[0][1])]
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, c0), (t1, c1) in zip(keys, keys[1:]):
        if t <= t1:
            return mix(c0, c1, smooth(0, 1, (t - t0) / (t1 - t0)))
    return keys[-1][1]


SEASON = {"shift": 0.0}  # half a year in the southern hemisphere


def set_hemisphere(hemisphere):
    if hemisphere not in ("north", "south"):
        raise ValueError(f"hemisphere must be 'north' or 'south', not {hemisphere!r}")
    SEASON["shift"] = 0.5 if hemisphere == "south" else 0.0


def season_month(month):
    """The northern month whose weather this calendar month has."""
    return (month + 5) % 12 + 1 if SEASON["shift"] else month


def year_t(day):
    t = (day.timetuple().tm_yday - 0.5) / 365.25
    return (t + SEASON["shift"]) % 1 if SEASON["shift"] else t


def snow_p(t):
    """Share of ground under snow, from a temperature curve that is coldest around 19 January."""
    return smooth(0.45, 0.85, math.cos(2 * math.pi * (t - 0.05)))


def leaf_density(t, phase=0.5):
    """Leaf cover; each tree (phase 0..1) drops its leaves on its own schedule."""
    return smooth(0.20, 0.33, t) * (1 - smooth(0.79 + .05 * phase, 0.86 + .05 * phase, t))


def autumn(t, phase=0.5):
    """How far a tree has turned; early trees (low phase) colour first, so canopies never go muddy."""
    return smooth(0.64 + .09 * phase, 0.69 + .09 * phase, t)


def blossom(t):
    return math.exp(-((t - 0.285) / 0.035) ** 2)


def flowering(t):
    return smooth(0.27, 0.34, t) * (1 - smooth(0.62, 0.72, t))


def ground(t):
    return interp(GROUND, t, cyclic=True)


def leaf(t, u, phase=0.5):
    return mix(interp(LEAF, t), ramp(AUTUMN, min(max(u, 0), 1)), autumn(t, phase))


def pine_green(t):
    return interp(PINE, t, cyclic=True)


# ---------- cells and plants ----------

def build_cells(weeks, low=3, span=22):
    counts = [c for w in weeks for _, c, _ in w]
    level, cmax = leveler(counts), max(counts + [1])
    out = []
    for i, w in enumerate(weeks):
        first = datetime.date.fromisoformat(w[0][2]) - datetime.timedelta(days=w[0][0])
        days = {d: c for d, c, _ in w}
        for j in range(7):
            c = days.get(j, 0)  # slots outside the calendar (future days) are plain ground
            day = first + datetime.timedelta(days=j)
            r = random.Random(i * 7919 + j * 104729)
            t = year_t(day)
            h = r.random()
            s = snow_p(t)
            snow = 2 if h < s - 0.12 else 1 if s > 0.04 and h < s + 0.12 else 0
            out.append({"i": i, "j": j, "c": c, "lv": level(c), "t": t, "day": day, "h": h, "h2": r.random(),
                        "h3": r.random(), "u": r.random(), "snow": snow, "z": height(c, cmax, low, span),
                        "pad": j not in days})
    return out


def depth(cell):
    return P(cell["i"] + .5, cell["j"] + .5)[1], cell["i"]


def plant(cell):
    """(kind, size) for a cell: trees on busy days, shrubs, flowers and rocks sparingly elsewhere."""
    lv, h2, h3 = cell["lv"], cell["h2"], cell["h3"]
    if cell.get("pond"):
        return None
    if lv >= 3:
        return ("pine" if h3 < .3 else "bloom" if h3 > .7 else "round"), 0.95 + 0.27 * (lv - 3) + 0.15 * cell["h"]
    if lv == 2:
        return (("round" if h3 > .3 else "pine"), 0.72) if h2 < .55 else ("shrub", 1.0)
    if lv == 1:
        return ("shrub", 0.9) if h2 < .3 else ("flowers", 1.0) if h2 < .7 else None
    if h2 < 0.04:
        return "rock", 1.0
    if h2 < 0.04 + 0.12 * flowering(cell["t"]):
        return "flowers", 1.0
    return None


def world(cells, kit):
    """Terrain and plants, painted back to front."""
    parts = []
    for cell in sorted(cells, key=depth):
        art = kit["tile"](cell)
        p = plant(cell)
        if p and p[0] in kit:
            x, y = P(cell["i"] + .5 + (cell["h"] - .5) * .22, cell["j"] + .5 + (cell["h2"] - .5) * .22, cell["z"])
            art += tag(kit[p[0]](x, y, p[1] * VIEW["s"], cell), "plant", type=p[0], x=x, y=y)
        parts.append(tag(art, "cell", i=cell["i"], j=cell["j"]))
    return "".join(parts)


def pick_pond(cells):
    """A quiet front-row cell in high summer gets the pond that feeds the waterfall."""
    front = [c for c in cells if c["j"] == 6 and 0.40 < c["t"] < 0.62]
    quiet = [c for c in front if not c["c"]] or front
    if not quiet:
        return None
    pond = min(quiet, key=lambda c: abs(c["t"] - 0.5))
    pond["pond"] = True
    return pond


# ---------- painterly plants (floating island, farm, archipelago) ----------

CLUSTERS = [(-3.9, 0.9, 3.3), (3.9, 1.1, 3.2), (0.2, 2.2, 3.4), (-2.3, -2.3, 3.5), (2.5, -2.0, 3.4), (0.0, -4.4, 3.3), (0.0, -0.4, 3.8)]


def shadow(x, y, r, cell):
    col = "#4d6390" if cell["snow"] == 2 else "#3d3a1c"
    return f'<ellipse cx="{x + .3 * r:.1f}" cy="{y + .15 * r:.1f}" rx="{r:.1f}" ry="{r * .42:.1f}" fill="{col}" opacity=".2"/>'


def trunk(x, y, k, th, color="#7b5a3c"):
    w0, w1 = 1.5 * k, .7 * k
    return (poly([(x - w0, y), (x, y + .4 * k), (x, y - th), (x - w1, y - th)], shade(color, .1)) +
            poly([(x, y + .4 * k), (x + w0, y), (x + w1, y - th), (x, y - th)], shade(color, -.2)))


def twigs(x, y, k, rng, snowy):
    out = []

    def branch(x0, y0, ang, length, w, lvl):
        x1, y1 = x0 + math.sin(ang) * length, y0 - math.cos(ang) * length
        out.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#6b4a32" stroke-width="{w:.2f}" stroke-linecap="round"/>')
        if snowy and lvl < 2:
            out.append(f'<line x1="{x0:.1f}" y1="{y0 - .5 * w:.1f}" x2="{x1:.1f}" y2="{y1 - .5 * w:.1f}" stroke="#fff" stroke-width="{w * .55:.2f}" stroke-linecap="round"/>')
        if lvl < 2:
            for da in (-0.5, 0.45):
                branch(x1, y1, ang + da + rng.uniform(-.15, .15), length * .66, w * .62, lvl + 1)

    for a in (-0.6, 0.05, 0.62):
        branch(x, y, a + rng.uniform(-.1, .1), 5.6 * k, 1.15 * k, 0)
    return "".join(out)


def paint_round(x, y, k, cell, bloom=False):
    t, u, ph = cell["t"], cell["u"], cell["h2"]
    d = leaf_density(t, ph)
    rng = random.Random(int(cell["h"] * 1e6))
    th = 8 * k
    out = [shadow(x, y, 6.5 * k, cell), trunk(x, y, k, th)]
    if d < 0.75:
        out.append(twigs(x, y - th * .55, k, rng, cell["snow"] > 0 and d < .1))
    if d > 0.04:
        cy, grow = y - th - 3.4 * k, (0.45 + 0.55 * d) * 1.12
        bl = blossom(t) if bloom else 0
        dark, mid, lite, dots = [], [], [], []
        for dx, dy, r in CLUSTERS:
            if rng.random() > 0.3 + 0.85 * d:
                continue  # sparse buds in spring, thinning leaves in late autumn
            c = leaf(t, u + rng.uniform(-.2, .2), min(max(ph + rng.uniform(-.12, .12), 0), 1))
            if bl > .05:
                c = mix(c, rng.choice(BLOSSOM), min(1, bl * 1.4))
            cx, ccy, rr = x + dx * k, cy + dy * k, r * k * grow
            dark.append(circ(cx + .9 * k, ccy + .9 * k, rr, shade(c, -.24)))
            mid.append(circ(cx, ccy, rr * .9, c))
            if dy < 1:
                lite.append(circ(cx - 1.1 * k, ccy - 1.2 * k, rr * .5, shade(c, .24)))
            if bl > .3 and rng.random() < .7:
                dots.append(circ(cx + rng.uniform(-rr, rr) * .6, ccy + rng.uniform(-rr, rr) * .6, .7 * k, "#fff"))
        out += dark + mid + lite + dots
    return "".join(out)


def paint_pine(x, y, k, cell):
    g = shade(pine_green(cell["t"]), (cell["u"] - .5) * .12)
    snow = snow_p(cell["t"])
    out = [shadow(x, y, 5.5 * k, cell), trunk(x, y, .8 * k, 3.4 * k, "#6e4f36")]
    base = y - 2.6 * k
    for w, lift in ((6.6, 0), (5.2, 4.4), (3.7, 8.6)):
        b, top, ww = base - lift * k, base - lift * k - 7.6 * k, w * k
        mid_y = b + 1.5 * k
        out.append(f'<path d="M{x:.1f} {top:.1f}L{x - ww:.1f} {b:.1f}Q{x - ww * .45:.1f} {b + 1.8 * k:.1f} {x:.1f} {mid_y:.1f}Z" fill="{shade(g, .14)}"/>'
                   f'<path d="M{x:.1f} {top:.1f}L{x + ww:.1f} {b:.1f}Q{x + ww * .45:.1f} {b + 1.8 * k:.1f} {x:.1f} {mid_y:.1f}Z" fill="{shade(g, -.22)}"/>')
        if snow > .2:
            cw, cb = ww * .55, top + (b - top) * .5
            op = f' opacity="{min(1, snow * 1.3):.2f}"'
            out.append(f'<path d="M{x:.1f} {top:.1f}L{x - cw:.1f} {cb:.1f}Q{x - cw * .5:.1f} {cb + 1.4 * k:.1f} {x:.1f} {cb + .6 * k:.1f}Z" fill="{SNOW}"{op}/>'
                       f'<path d="M{x:.1f} {top:.1f}L{x + cw:.1f} {cb:.1f}Q{x + cw * .5:.1f} {cb + 1.4 * k:.1f} {x:.1f} {cb + .6 * k:.1f}Z" fill="{SNOW_R}"{op}/>')
    return "".join(out)


def paint_shrub(x, y, k, cell):
    t = cell["t"]
    evergreen = leaf_density(t) < .3
    c = shade(pine_green(t), .12) if evergreen else leaf(t, cell["u"])
    out = [shadow(x, y, 3.6 * k, cell)]
    for dx, dy, r in ((-2.1, -.4, 2.2), (2.1, -.2, 2.1), (0, -2.0, 2.5)):
        out.append(circ(x + dx * k + .6 * k, y + dy * k - 1.4 * k + .6 * k, r * k, shade(c, -.22)))
    for dx, dy, r in ((-2.1, -.4, 2.2), (2.1, -.2, 2.1), (0, -2.0, 2.5)):
        out.append(circ(x + dx * k, y + dy * k - 1.4 * k, r * k * .88, c))
    out.append(circ(x - .9 * k, y - 4.2 * k, 1.1 * k, shade(c, .25)))
    if evergreen and cell["snow"]:
        out.append(f'<ellipse cx="{x:.1f}" cy="{y - 5 * k:.1f}" rx="{2.4 * k:.1f}" ry="{1 * k:.1f}" fill="{SNOW}"/>')
    return "".join(out)


def paint_flowers(x, y, k, cell):
    if flowering(cell["t"]) < .15:
        return ""
    rng = random.Random(int(cell["h2"] * 1e6))
    out = []
    for _ in range(5):
        fx, fy = x + rng.uniform(-4, 4) * k, y + rng.uniform(-1.6, 1.6) * k
        out.append(f'<line x1="{fx:.1f}" y1="{fy:.1f}" x2="{fx:.1f}" y2="{fy - 1.8 * k:.1f}" stroke="#4f8a3c" stroke-width="{.5 * k:.2f}"/>'
                   + circ(fx, fy - 1.9 * k, .95 * k, rng.choice(FLOWER)))
    return "".join(out)


def paint_rock(x, y, k, cell):
    pts = [(x - 3 * k, y + .5 * k), (x - 2 * k, y - 2 * k), (x + .4 * k, y - 2.9 * k), (x + 3 * k, y - 1 * k), (x + 2.6 * k, y + .8 * k)]
    out = shadow(x, y, 3.4 * k, cell) + poly(pts, "#b1b6bd") + poly([pts[2], pts[3], pts[4], (x + .2 * k, y + .9 * k)], "#8f959d")
    if cell["snow"] == 2:
        out += poly([pts[1], pts[2], pts[3], (x + .3 * k, y - 1.6 * k)], SNOW)
    return out


def paint_tile(cell, z0=0.0, edge=True):
    i, j, z = cell["i"], cell["j"], cell["z"]
    top = shade(ground(cell["t"]), (cell["h"] - .5) * .1)
    if cell["snow"] == 2:
        top = shade(SNOW, -cell["h3"] * .035)
        band = (top, SNOW_L, SNOW_R)
    else:
        band = faces(top, .1, .14)
    seam = f' stroke="{top}" stroke-width=".5" stroke-linejoin="round"' if edge else ""
    out = (block(i, i + 1, j, j + 1, z0, z - 2.4, faces("#c49167", .3, .15)) +
           block(i, i + 1, j, j + 1, z - 2.4, z, (top, band[1], band[2]), "", seam))
    if cell.get("pond"):
        out += poly([P(i + .14, j + .14, z), P(i + .86, j + .14, z), P(i + .86, j + 1, z), P(i + .14, j + 1, z)], "url(#pond)")
        x, y = P(i + .5, j + .55, z)
        out += (f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="2" ry="1" fill="none" stroke="#fff" stroke-width=".6">'
                '<animate attributeName="rx" values="1;7" dur="2.4s" repeatCount="indefinite"/>'
                '<animate attributeName="ry" values=".5;3" dur="2.4s" repeatCount="indefinite"/>'
                '<animate attributeName="opacity" values=".9;0" dur="2.4s" repeatCount="indefinite"/></ellipse>')
    elif cell["snow"] == 1:
        rng = random.Random(int(cell["h3"] * 1e6))
        for _ in range(2 + round(4 * snow_p(cell["t"]))):  # more, larger patches the colder it is
            x, y = P(i + rng.uniform(.25, .75), j + rng.uniform(.25, .75), z)
            r = rng.uniform(1.6, 3.6) * VIEW["s"] * (.6 + snow_p(cell["t"]))
            out += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r * .48:.1f}" fill="{SNOW}" opacity=".95"/>'
    return out


PAINT = {"tile": paint_tile, "round": paint_round, "bloom": lambda x, y, k, c: paint_round(x, y, k, c, True),
         "pine": paint_pine, "shrub": paint_shrub, "flowers": paint_flowers, "rock": paint_rock}


# ---------- island body: slab, rocky underside, waterfall, sky ----------

SOIL_DEFS = ('<linearGradient id="soil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c49167"/><stop offset="1" stop-color="#8b6040"/></linearGradient>'
             '<linearGradient id="soil2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a97951"/><stop offset="1" stop-color="#6f4b32"/></linearGradient>'
             '<linearGradient id="pond" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9fdcf5"/><stop offset="1" stop-color="#5fb3e0"/></linearGradient>'
             '<linearGradient id="fall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a6dcf4" stop-opacity=".95"/>'
             '<stop offset=".7" stop-color="#cdeefa" stop-opacity=".6"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>')


def slab(n, rng, tones=("#9d6c48", "#86593b", "#6e4930", "#5b3c28"), slab_z=-30, deep=48, roots=True):
    """Slab sides plus a faceted rocky cone hanging under the island."""
    out = [block(0, n, 0, 7, slab_z, 0, ("#000", "url(#soil)", "url(#soil2)"))]
    xs = [i * n / 18 for i in range(19)]
    lows = [P(i, 3.5, slab_z - deep * math.sin(math.pi * i / n) ** .65 * rng.uniform(.7, 1.05) - 4) for i in xs]
    tops = [P(i, 7, slab_z) for i in xs]
    for k in range(18):
        out.append(poly([tops[k], tops[k + 1], lows[k + 1], lows[k]], tones[(k + (k % 3 == 0)) % 2 + (1 if k % 5 == 2 else 0)]))
    out.append(poly([P(n, 7, slab_z), P(n, 0, slab_z), lows[-1]], tones[2]))
    out.append(poly([tops[-1], P(n, 7, slab_z), lows[-1]], tones[1]))
    for k in range(1, 18, 2):  # darker crevices make it read as rock
        out.append(poly([tops[k], lows[k], (lows[k][0] + 3, lows[k][1] - 6)], tones[3], ' opacity=".55"'))
    if roots:
        for k in range(1, 18, 3):
            x, y = tops[k]
            dx, ln = rng.uniform(-6, 6), rng.uniform(10, 22)
            out.append(f'<path d="M{x:.1f} {y:.1f}q{dx:.1f} {ln * .5:.1f} {dx * .4:.1f} {ln:.1f}" fill="none" stroke="#6b4a2e" stroke-width=".9" opacity=".6"/>')
    return "".join(out)


def waterfall(cell, slab_z=-30, stripes=True):
    i, z = cell["i"], cell["z"]
    a, b = i + .2, i + .8
    xa, ya = P(a, 7, slab_z)
    xb, yb = P(b, 7, slab_z)
    out = [poly([P(a, 7, z - .4), P(b, 7, z - .4), (xb, yb), (xa, ya)], "url(#pond)"),
           poly([(xa, ya), (xb, yb), (xb, H + 10), (xa, H + 10)], "url(#fall)")]
    if stripes:
        for f, dur in ((.22, .8), (.5, .65), (.78, .9)):
            x0, y0 = P(a + (b - a) * f, 7, z - .4)
            x1 = xa + (xb - xa) * f
            out.append(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {ya + (yb - ya) * f:.1f}L{x1:.1f} {H + 10}" fill="none" stroke="#fff" '
                       f'stroke-width="1.1" stroke-opacity=".75" stroke-dasharray="5 9" stroke-linecap="round">'
                       f'<animate attributeName="stroke-dashoffset" values="14;0" dur="{dur}s" repeatCount="indefinite"/></path>')
    for f in (.3, .7):
        x, y = xa + (xb - xa) * f, ya + (yb - ya) * f
        out.append(f'<circle cx="{x:.1f}" cy="{y + 3:.1f}" r="2" fill="#fff" opacity=".6">'
                   f'<animate attributeName="r" values="1.5;3.5;1.5" dur="{1.1 + f:.1f}s" repeatCount="indefinite"/></circle>')
    return tag("".join(out), "waterfall")


def bob(content, amp=6, dur=6, begin=0.0):
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -{amp};0 0" keyTimes="0;0.5;1" '
            f'calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite"/>{content}</g>')


# ---------- seasonal particles, only over the weeks where they belong ----------

def falling(x, y, rng, shape, fall=52, sway=6, spin=False, dur=(6, 9)):
    d = rng.uniform(*dur)
    b = rng.uniform(0, d)
    inner = shape
    if spin:
        inner = (f'<g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="{rng.uniform(2.5, 4):.1f}s" '
                 f'repeatCount="indefinite"/>{shape}</g>')
    loop = f'dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"'
    return (f'<g transform="translate({x:.1f} {y - fall - rng.uniform(0, 22):.1f})"><g>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;{sway} {fall * .33:.0f};{-sway} {fall * .66:.0f};{sway * .5:.0f} {fall}" {loop}/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.15;0.8;1" {loop}/>{inner}</g></g>')


def butterfly(x, y, rng, wing):
    c = rng.choice(["#fde68a", "#ffffff", "#c7d2fe", "#fbcfe8"])
    d = rng.uniform(6, 9)
    wings = (f'<g><animateTransform attributeName="transform" type="scale" values="1 1;0.2 1;1 1" dur=".32s" repeatCount="indefinite"/>'
             f'{wing(c)}</g>')
    return (f'<g transform="translate({x:.1f} {y - 14:.1f})"><g><animateTransform attributeName="transform" type="translate" '
            f'values="0 0;12 -7;24 1;11 8;0 0" dur="{d:.1f}s" begin="-{rng.uniform(0, d):.1f}s" repeatCount="indefinite"/>{wings}</g></g>')


SHAPES = {
    "paint": {
        "snow": lambda rng: circ(0, 0, rng.uniform(1.2, 1.9), "#fff", ' stroke="#a7bad0" stroke-width=".45"'),
        "petal": lambda rng: f'<ellipse rx="2" ry="1.1" fill="{rng.choice(BLOSSOM)}"/>',
        "leaf": lambda rng: f'<path d="M0 -2.6Q2.1 0 0 2.6Q-2.1 0 0 -2.6Z" fill="{rng.choice(AUTUMN)}"/>',
        "wing": lambda c: f'<ellipse cx="-2" rx="2.2" ry="1.6" fill="{c}" stroke="#8a7a5a" stroke-width=".3"/><ellipse cx="2" rx="2.2" ry="1.6" fill="{c}" stroke="#8a7a5a" stroke-width=".3"/>',
    },
    "poly": {
        "snow": lambda rng: '<path d="M0 -1.8L1.5 0L0 1.8L-1.5 0Z" fill="#fff" stroke="#a7bad0" stroke-width=".4"/>',
        "petal": lambda rng: f'<path d="M0 -2L1.8 1.4L-1.6 1.2Z" fill="{rng.choice(BLOSSOM)}"/>',
        "leaf": lambda rng: f'<path d="M0 -2.6L2 1.6L-2 1.6Z" fill="{rng.choice(AUTUMN)}"/>',
        "wing": lambda c: f'<path d="M0 0L-4 -2.4L-3.2 2Z" fill="{c}"/><path d="M0 0L4 -2.4L3.2 2Z" fill="{c}"/>',
    },
    "vox": {
        "snow": lambda rng: '<rect x="-1.4" y="-1.4" width="2.8" height="2.8" fill="#fff" stroke="#a7bad0" stroke-width=".4"/>',
        "petal": lambda rng: f'<rect x="-1.3" y="-1.3" width="2.6" height="2.6" fill="{rng.choice(BLOSSOM)}"/>',
        "leaf": lambda rng: f'<rect x="-1.6" y="-1.6" width="3.2" height="3.2" fill="{rng.choice(AUTUMN)}"/>',
        "wing": lambda c: f'<rect x="-4" y="-1.6" width="3.4" height="3.2" fill="{c}"/><rect x=".6" y="-1.6" width="3.4" height="3.2" fill="{c}"/>',
    },
}


def particles(cells, rng, style="paint", density=1.0):
    shape = SHAPES[style]
    zones = [("snow", 34, lambda c: snow_p(c["t"]) > .55), ("petal", 16, lambda c: blossom(c["t"]) > .35),
             ("leaf", 22, lambda c: autumn(c["t"]) > .5 and leaf_density(c["t"]) > .25),
             ("butterfly", 6, lambda c: flowering(c["t"]) > .7)]
    out = []
    for kind, n, test in zones:
        pool = [c for c in cells if test(c)]
        for _ in range(round(n * density) if pool else 0):
            c = rng.choice(pool)
            x, y = P(c["i"] + rng.random(), c["j"] + rng.random(), c["z"])
            if kind == "butterfly":
                out.append(tag(butterfly(x, y, rng, shape["wing"]), "particle", type=kind))
            else:
                out.append(tag(falling(x, y, rng, shape[kind](rng), spin=kind != "snow",
                                       sway=4 if kind == "snow" else 8, dur=(7, 11) if kind == "snow" else (6, 9)), "particle", type=kind))
    return "".join(out)


def strata(gid, n, tones, period=9.0):
    """Repeating rock layers that run parallel to the ground on one kind of isometric face (n = unit normal)."""
    nx, ny = n
    length = abs(ny) * period  # a vertical step of one period moves this far along n
    edges = [0, .32, .5, .8, 1]
    stops = "".join(f'<stop offset="{edges[k]}" stop-color="{c}"/><stop offset="{edges[k + 1]}" stop-color="{c}"/>'
                    for k, c in enumerate(tones))
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" spreadMethod="repeat" x1="0" y1="0" '
            f'x2="{nx * length:.3f}" y2="{ny * length:.3f}">{stops}</linearGradient>')


ROCK = ["#b2805a", "#9d6c48", "#a9784f", "#8b5e3d"]
_nl = math.hypot(U[1] / U[0], 1)
STRATA_DEFS = (strata("strataL", (U[1] / U[0] / _nl, -1 / _nl), ROCK) +
               strata("strataR", (-math.sqrt(.5), -math.sqrt(.5)), [shade(c, -.16) for c in ROCK]))


def prop(month, c):
    """One small prop that fits the month, standing on cell c."""
    i, j, z, k = c["i"], c["j"], c["z"], VIEW["s"]
    x, y = P(i + .5, j + .5, z)
    g = lambda a, b, h=0.0: P(i + a, j + b, z + h)
    at = lambda pts: [(x + dx * k, y + dy * k) for dx, dy in pts]
    rnd = lambda dx, dy, r, fill, extra="": circ(x + dx * k, y + dy * k, r * k, fill, extra)
    line = lambda p0, p1, col, w: f'<path d="M{p0[0]:.1f} {p0[1]:.1f}L{p1[0]:.1f} {p1[1]:.1f}" stroke="{col}" stroke-width="{w * k:.2f}" stroke-linecap="round"/>'
    shade_ = lambda r: f'<ellipse cx="{x + .9 * k:.1f}" cy="{y + .4 * k:.1f}" rx="{r * k:.1f}" ry="{r * .42 * k:.1f}" fill="#3d3a1c" opacity=".2"/>'
    snowy = ' stroke="#c3d2e1" stroke-width=".4"'
    if month == 1:  # snowman
        return (shade_(4.6) + rnd(0, -3.7, 3.8, "#fbfdff", snowy) + rnd(0, -9.3, 2.7, "#fbfdff", snowy) +
                poly(at([(-2.5, -7.3), (2.5, -7.3), (2.5, -6.3), (-2.5, -6.3)]), "#e2553f") +
                poly(at([(1.1, -6.6), (2.3, -6.6), (2.7, -4.2), (1.6, -4.2)]), "#c9412f") +
                poly(at([(.4, -9.5), (3.1, -9), (.4, -8.6)]), "#f08a24") +
                rnd(-.9, -10, .4, "#33363b") + rnd(.8, -10.2, .4, "#33363b") +
                poly(at([(-2, -11.6), (2, -11.6), (2, -12.1), (-2, -12.1)]), "#33363b") +
                poly(at([(-1.3, -12.1), (1.3, -12.1), (1.3, -14.6), (-1.3, -14.6)]), "#33363b"))
    if month == 2:  # red sled
        return (shade_(4.4) + poly([g(.22, .34, 2.4), g(.76, .34, 2.4), g(.76, .62, 2.4), g(.22, .62, 2.4)], "#d24a3c") +
                poly([g(.22, .62, 2.4), g(.76, .62, 2.4), g(.76, .62, 1.5), g(.22, .62, 1.5)], "#9b3027") +
                "".join(f'<path d="M{g(.18, b, .4)[0]:.1f} {g(.18, b, .4)[1]:.1f}L{g(.82, b, .4)[0]:.1f} {g(.82, b, .4)[1]:.1f}'
                        f'Q{g(.94, b, .4)[0]:.1f} {g(.94, b, .4)[1]:.1f} {g(.9, b, 2.6)[0]:.1f} {g(.9, b, 2.6)[1]:.1f}" '
                        f'fill="none" stroke="#5b3f2b" stroke-width="{.8 * k:.2f}"/>' for b in (.38, .6)))
    if month == 3:  # birdhouse on a pole
        return (shade_(2.6) + line(g(.5, .5), g(.5, .5, 14), "#7b5a3c", 1.1) +
                block(i + .42, i + .58, j + .42, j + .58, z + 13.5, z + 19, faces("#e9b955", .25, .16)) +
                poly([g(.58, .38, 18.6), g(.58, .62, 18.6), g(.58, .5, 22)], "#b08a52") +
                poly([g(.36, .5, 22), g(.64, .5, 22), g(.64, .68, 18.4), g(.36, .68, 18.4)], "#c2533f") +
                circ(*g(.5, .58, 16.2), .9 * k, "#4a3426"))
    if month == 4:  # bench under the blossom
        wood = faces("#b9844f", .25, .18)
        return (shade_(4.4) + "".join(line(g(a, .62), g(a, .62, 3.2), "#6b4a32", .9) for a in (.3, .74)) +
                block(i + .26, i + .78, j + .44, j + .64, z + 3.2, z + 4, wood) +
                block(i + .26, i + .78, j + .4, j + .45, z + 4, z + 7.4, wood))
    if month == 5:  # straw beehive
        out = shade_(4)
        for r, h in ((3.4, 1.2), (3.2, 3.1), (2.7, 4.9), (1.9, 6.5), (1, 7.6)):
            out += f'<ellipse cx="{x:.1f}" cy="{y - h * k:.1f}" rx="{r * k:.1f}" ry="{r * .58 * k:.1f}" fill="#e7b450" stroke="#b07f2a" stroke-width=".4"/>'
        return out + f'<ellipse cx="{x + .6 * k:.1f}" cy="{y - .9 * k:.1f}" rx="{.9 * k:.1f}" ry="{.6 * k:.1f}" fill="#5a3d1c"/>'
    if month == 6:  # picnic blanket and basket
        out = poly([g(.12, .18, .1), g(.88, .18, .1), g(.88, .84, .1), g(.12, .84, .1)], "#e0574c")
        for f in (.37, .63):
            out += poly([g(f - .06, .18, .1), g(f + .06, .18, .1), g(f + .06, .84, .1), g(f - .06, .84, .1)], "#fff", ' opacity=".7"')
            out += poly([g(.12, f - .06, .1), g(.88, f - .06, .1), g(.88, f + .06, .1), g(.12, f + .06, .1)], "#fff", ' opacity=".7"')
        h0, h1 = g(.6, .42, 2.6), g(.78, .42, 2.6)
        return (out + block(i + .58, i + .8, j + .32, j + .5, z, z + 2.6, faces("#c98f4e", .25, .18)) +
                f'<path d="M{h0[0]:.1f} {h0[1]:.1f}Q{(h0[0] + h1[0]) / 2:.1f} {h0[1] - 4 * k:.1f} {h1[0]:.1f} {h1[1]:.1f}" fill="none" '
                f'stroke="#8a5d36" stroke-width="{.7 * k:.2f}"/>')
    if month == 7:  # camping tent
        return (shade_(5) + poly([g(.22, .5, 9), g(.8, .5, 9), g(.8, .82, 0), g(.22, .82, 0)], "#f0913f") +
                poly([g(.8, .18, 0), g(.8, .82, 0), g(.8, .5, 9)], "#c9692a") +
                poly([g(.8, .38, 0), g(.8, .62, 0), g(.8, .5, 5.2)], "#6e3812"))
    if month == 8:  # hay bales
        out = ""
        for dx, dy in ((-2.2, -1), (2.4, 1)):
            cx, cy = x + dx * k, y + dy * k
            out += (f'<ellipse cx="{cx + .8 * k:.1f}" cy="{cy + .3 * k:.1f}" rx="{3.4 * k:.1f}" ry="{1.4 * k:.1f}" fill="#3d3a1c" opacity=".2"/>'
                    f'<path d="M{cx - 3 * k:.1f} {cy:.1f}V{cy - 3.6 * k:.1f}A{3 * k:.1f} {1.6 * k:.1f} 0 0 1 {cx + 3 * k:.1f} {cy - 3.6 * k:.1f}'
                    f'V{cy:.1f}A{3 * k:.1f} {1.6 * k:.1f} 0 0 1 {cx - 3 * k:.1f} {cy:.1f}Z" fill="#d9a945"/>'
                    f'<ellipse cx="{cx:.1f}" cy="{cy - 3.6 * k:.1f}" rx="{3 * k:.1f}" ry="{1.6 * k:.1f}" fill="#f0cb6c" stroke="#c99a3c" stroke-width=".4"/>')
        return out
    if month == 9:  # scarecrow
        return (shade_(3) + line(g(.5, .5), g(.5, .5, 15), "#7b5a3c", 1) + line(g(.5, .22, 11.5), g(.5, .78, 11.5), "#7b5a3c", .9) +
                poly(at([(-2.3, -12.4), (2.3, -12.4), (1.9, -6.8), (-1.9, -6.8)]), "#5f8fd1") +
                rnd(0, -14.3, 2, "#ebcf95") +
                f'<ellipse cx="{x:.1f}" cy="{y - 15.6 * k:.1f}" rx="{3.6 * k:.1f}" ry="{1.1 * k:.1f}" fill="#b98a3e"/>' +
                poly(at([(-1.4, -15.8), (1.4, -15.8), (1, -17.6), (-1, -17.6)]), "#a77a33"))
    if month == 10:  # pumpkin cart
        out = shade_(5.2) + block(i + .24, i + .72, j + .3, j + .6, z + 2.4, z + 5, faces("#a9764b", .25, .18))
        for a, b in ((.34, .42), (.5, .38), (.62, .48), (.44, .52)):
            px, py = g(a, b, 5.6)
            out += (f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{1.8 * k:.1f}" ry="{1.35 * k:.1f}" fill="#ef8a2c" stroke="#c76a1d" stroke-width=".4"/>'
                    f'<path d="M{px:.1f} {py - 1.2 * k:.1f}v{-1 * k:.1f}" stroke="#5f7a2e" stroke-width="{.6 * k:.2f}"/>')
        for a in (.34, .62):
            out += circ(*g(a, .6, 2.2), 2 * k, "#6b4a32", ' stroke="#4a3221" stroke-width=".5"') + circ(*g(a, .6, 2.2), .5 * k, "#c9a26b")
        px, py = g(.86, .78)
        return out + f'<ellipse cx="{px:.1f}" cy="{py - 1.2 * k:.1f}" rx="{2.2 * k:.1f}" ry="{1.6 * k:.1f}" fill="#ef8a2c" stroke="#c76a1d" stroke-width=".4"/>'
    if month == 11:  # woodpile
        out = shade_(4.6) + block(i + .22, i + .82, j + .36, j + .66, z, z + 6.4, faces("#7d5636", .2, .2))
        for row in range(3):
            for col in range(4 - row):
                cx, cy = g(.3 + col * .15 + row * .075, .66, 1.3 + row * 2.4)
                out += circ(cx, cy, 1.25 * k, "#dcb57f", ' stroke="#8a5d36" stroke-width=".45"') + circ(cx, cy, .35 * k, "#b48a55")
        return out
    # December: a glowing lantern on a post
    lx, ly = g(.5, .5, 15)
    return (shade_(2.6) + line(g(.5, .5), g(.5, .5, 15), "#4b5563", 1.1) +
            f'<circle cx="{lx:.1f}" cy="{ly - 3 * k:.1f}" r="{7 * k:.1f}" fill="#ffd76a" opacity=".3">'
            '<animate attributeName="opacity" values=".22;.42;.3;.22" dur="1.9s" repeatCount="indefinite"/></circle>' +
            poly(at([(-1.9, -20.4), (1.9, -20.4), (1.9, -15.2), (-1.9, -15.2)]), "#ffe9a3", ' stroke="#4b5563" stroke-width=".6"') +
            poly(at([(-2.6, -20.4), (2.6, -20.4), (0, -22.6)]), "#4b5563"))
