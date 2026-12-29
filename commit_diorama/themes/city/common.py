"""Shared pieces of the city themes: street-grid projection, buildings, trees, traffic."""
import math
import random
import re

from ...engine import faces, shade, tag
from ...data import leveler


OX, OY = 112, 95
U, V = (12.0, 5.1), (-7.0, 7.0)   # screen step for one world unit along a week / a weekday
RW, AW, M = 0.5, 0.7, 0.35        # cross-street width, avenue width, border round the board (world units)


# ---------- geometry ----------

def Q(x, y, z=0.0):
    return OX + x * U[0] + y * V[0], OY + x * U[1] + y * V[1] - z


def D(x, y, z=0.0):
    """Screen offset of a world offset, for shapes drawn around a moving origin."""
    return x * U[0] + y * V[0], x * U[1] + y * V[1] - z


def wx(i):
    return i + RW * (i // 4)


def wy(j):
    return j + (AW if j >= 4 else 0)


def extent(n):
    return wx(n - 1) + 1, 7 + AW


def streets(n):
    """World x ranges of the cross streets."""
    return [(wx(4 * k) - RW, wx(4 * k)) for k in range(1, (n - 1) // 4 + 1)]


def lots(weeks):
    """(week, weekday, count, x, y) per calendar day; x, y is the lot's back corner in world units."""
    return [(i, d, c, wx(i), wy(d)) for i, w in enumerate(weeks) for d, c, _ in w]


def scale(weeks):
    counts = [c for w in weeks for _, c, _ in w]
    return leveler(counts), max(counts + [1])


# ---------- primitives ----------

def d_(ps):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in ps) + "Z"


def poly(ps, fill, extra=""):
    return f'<path d="{d_(ps)}" fill="{fill}"{extra}/>'


def multi(quads, fill, extra=""):
    return f'<path d="{"".join(d_(q) for q in quads)}" fill="{fill}"{extra}/>' if quads else ""


def line(a, b, color, width=1.0, extra=""):
    return f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke="{color}" stroke-width="{width}"{extra}/>'


def box(x0, x1, y0, y1, z0, z1, colors, extra="", q=Q):
    """Front (+y), right (+x) and top faces of a box; colors = (top, front, right)."""
    top, left, right = colors
    return (poly([q(x0, y1, z0), q(x1, y1, z0), q(x1, y1, z1), q(x0, y1, z1)], left, extra) +
            poly([q(x1, y0, z0), q(x1, y1, z0), q(x1, y1, z1), q(x1, y0, z1)], right, extra) +
            poly([q(x0, y0, z1), q(x1, y0, z1), q(x1, y1, z1), q(x0, y1, z1)], top, extra))


def fq(x0, x1, y1, u0, u1, z0, z1):
    """Quad on a front (+y) face, u from its left to its right edge."""
    a, b = x0 + (x1 - x0) * u0, x0 + (x1 - x0) * u1
    return [Q(a, y1, z0), Q(b, y1, z0), Q(b, y1, z1), Q(a, y1, z1)]


def rq(x1, y0, y1, u0, u1, z0, z1):
    """Quad on a right (+x) face, u from its back to its front edge."""
    a, b = y0 + (y1 - y0) * u0, y0 + (y1 - y0) * u1
    return [Q(x1, a, z0), Q(x1, b, z0), Q(x1, b, z1), Q(x1, a, z1)]


def top_quad(x0, x1, y0, y1, z):
    return [Q(x0, y0, z), Q(x1, y0, z), Q(x1, y1, z), Q(x0, y1, z)]


def windows(x0, x1, y0, y1, z0, z1, nf, nr, floor=4.0, win=2.2, pad=0.22):
    """Window quads on the front and right faces, one row per floor from z0 up to z1."""
    f, r, z = [], [], z0
    while z + win <= z1 + 1e-6:
        f += [fq(x0, x1, y1, (k + pad) / nf, (k + 1 - pad) / nf, z, z + win) for k in range(nf)]
        r += [rq(x1, y0, y1, (k + pad) / nr, (k + 1 - pad) / nr, z, z + win) for k in range(nr)]
        z += floor
    return f, r


def glaze(f, r, glass, frame=None, width=0.8):
    st = f' stroke="{frame}" stroke-width="{width}" stroke-linejoin="round"' if frame else ""
    return multi(f, glass, st) + multi(r, shade(glass, -0.15), st)


# ---------- animation ----------

def rise(content, x, y, delay, dur=0.8):
    """Grow content out of the ground at world point (x, y) with a small overshoot, once."""
    bx, by = Q(x, y)
    t = delay + dur
    return tag(f'<g transform="translate({bx:.1f} {by:.1f})"><g>'
            f'<animateTransform attributeName="transform" type="scale" values="1 0.02;1 0.02;1 1.06;1 1" '
            f'keyTimes="0;{delay / t:.3f};{(delay + dur * .7) / t:.3f};1" calcMode="spline" '
            f'keySplines="0 0 1 1;0.3 0.7 0.4 1;0.4 0 0.6 1" dur="{t:.2f}s" fill="freeze"/>'
            f'<g transform="translate({-bx:.1f} {-by:.1f})">{content}</g></g></g>', "building", x=bx, y=by, delay=float(delay))


def fall(content, delay):
    """Drop content in from just above, with a bounce. It waits far above the card (clipped) until then."""
    t = delay + 0.55
    k1, k2, k3 = delay / t, (delay + 0.01) / t, (delay + 0.4) / t
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 -900;0 -900;0 -45;0 1.5;0 0" '
            f'keyTimes="0;{k1:.4f};{k2:.4f};{k3:.4f};1" calcMode="spline" '
            f'keySplines="0 0 1 1;0 0 1 1;0.5 0 1 1;0.3 0.6 0.5 1" dur="{t:.2f}s" fill="freeze"/>{content}</g>')


def traffic(a, b, count, speed, rng, shape):
    """`count` vehicles spread along the straight world route a -> b, looping at constant speed.
    Each sits at its own spot when animations are off; the motion path is relative to that spot."""
    sa, sb = Q(*a), Q(*b)
    dur = math.dist(sa, sb) / speed
    out = []
    for k in range(count):
        f = (k + rng.uniform(0, .6)) / count
        p = (sa[0] + (sb[0] - sa[0]) * f, sa[1] + (sb[1] - sa[1]) * f)
        rel = (f"M0 0L{sb[0] - p[0]:.1f} {sb[1] - p[1]:.1f}M{sa[0] - p[0]:.1f} {sa[1] - p[1]:.1f}L0 0")
        out.append(tag(f'<g transform="translate({p[0]:.1f} {p[1]:.1f})"><animateMotion path="{rel}" dur="{dur:.1f}s" '
                       f'calcMode="paced" repeatCount="indefinite"/>{shape(rng)}</g>', "vehicle"))
    return "".join(out)


def board_clip(n, cid="board", lift=16):
    X, Y = extent(n)
    return (f'<clipPath id="{cid}"><path d="{d_([Q(-M, -M, lift), Q(X + M, -M, lift), Q(X + M, Y + M + 2, 0), Q(-M, Y + M + 2, 0)])}"/>'
            '</clipPath>')


def paint(ground, rows, between, top=""):
    """Painter's order: ground, then weekday rows back to front (each sorted by x), with layers between rows."""
    out = [ground]
    for j in range(7):
        out += [s for _, s in sorted(rows[j], key=lambda t: t[0])]
        out += between[j]
    return "".join(out) + top


# ---------- props ----------

GREENS = ("#6dbb5a", "#7fc763", "#5aa64f", "#8ccf6a")


def tree(x, y, z=0.0, s=1.0, leaf="#6dbb5a", kind="round"):
    sx, sy = Q(x, y, z)
    return tag(_tree_art(sx, sy, s, leaf, kind), "tree", x=sx, y=sy)


def _tree_art(sx, sy, s, leaf, kind):
    out = f'<ellipse cx="{sx + 2.6 * s:.1f}" cy="{sy + .5:.1f}" rx="{5.6 * s:.1f}" ry="{2.2 * s:.1f}" fill="#1f2937" opacity=".13"/>'
    if kind == "pine":
        out += f'<rect x="{sx - .8 * s:.1f}" y="{sy - 4 * s:.1f}" width="{1.6 * s:.1f}" height="{4 * s:.1f}" fill="#7a5134"/>'
        for w, top, base in ((5.4, 12, 3), (4.4, 16, 7.5), (3.2, 19.5, 11.5)):
            out += (poly([(sx - w * s, sy - base * s), (sx, sy - top * s), (sx, sy - (base - 1.4) * s)], shade(leaf, .12)) +
                    poly([(sx, sy - top * s), (sx + w * s, sy - base * s), (sx, sy - (base - 1.4) * s)], shade(leaf, -.18)))
        return out
    dark, light = shade(leaf, -.2), shade(leaf, .3)
    out += (f'<rect x="{sx - .9 * s:.1f}" y="{sy - 7 * s:.1f}" width="{1.8 * s:.1f}" height="{7 * s:.1f}" rx=".6" fill="#7a5134"/>'
            f'<circle cx="{sx + 1.9 * s:.1f}" cy="{sy - 9.6 * s:.1f}" r="{4.6 * s:.1f}" fill="{dark}"/>'
            f'<circle cx="{sx - 1.9 * s:.1f}" cy="{sy - 10 * s:.1f}" r="{4.4 * s:.1f}" fill="{leaf}"/>'
            f'<circle cx="{sx + .2 * s:.1f}" cy="{sy - 13.2 * s:.1f}" r="{4.4 * s:.1f}" fill="{leaf}"/>'
            f'<circle cx="{sx - 1.5 * s:.1f}" cy="{sy - 14 * s:.1f}" r="{2.3 * s:.1f}" fill="{light}"/>')
    if kind == "blossom":
        rng = random.Random(round(sx * 7 + sy))
        out += "".join(f'<circle cx="{sx + rng.uniform(-5, 5) * s:.1f}" cy="{sy - rng.uniform(7, 16) * s:.1f}" '
                       f'r="{rng.uniform(.6, 1):.1f}" fill="#fff" opacity=".9"/>' for _ in range(7))
    return out


def tile(x, y, color, z=0.5):
    return box(x + .04, x + .96, y + .04, y + .96, 0, z, faces(color, .15, .2))


def fountain(x, y, z):
    cx, cy = Q(x, y, z)
    return (f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="6.4" ry="2.9" fill="#c3cad3"/>'
            f'<ellipse cx="{cx:.1f}" cy="{cy - .7:.1f}" rx="5.1" ry="2.1" fill="#7cc7ea"/>'
            f'<path d="M{cx:.1f} {cy - 1:.1f}v-5" stroke="#e6f6ff" stroke-width="1.4" stroke-linecap="round"/>'
            f'<circle cx="{cx:.1f}" cy="{cy - 6.4:.1f}" r="1.6" fill="#e6f6ff">'
            '<animate attributeName="r" values="1.2;2.1;1.2" dur="1.4s" repeatCount="indefinite"/></circle>')


def bench(x, y, z):
    return box(x - .14, x + .14, y - .04, y + .04, z + 1, z + 1.8, faces("#a8714a", .25, .2))


def flowers(x, y, z, rng):
    out = ""
    for _ in range(7):
        sx, sy = Q(x + rng.uniform(-.14, .14), y + rng.uniform(-.14, .14), z)
        out += f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="1.1" fill="{rng.choice(("#f87171", "#fbbf24", "#f472b6", "#fff"))}"/>'
    return out


def park(x, y, rng, leaves=GREENS, kinds=("round", "round", "pine"), z=0.5, density=1.0):
    """Mostly open lawn, so the streets and buildings stay readable: paths, flower beds, a plaza, a few trees."""
    r, out = rng.random(), ""
    if r < .12:
        out += poly(top_quad(x + .2, x + .8, y + .2, y + .8, z), "#ece4d4")
        out += fountain(x + .5, y + .52, z) + tree(x + .84, y + .84, z, .62, rng.choice(leaves), rng.choice(kinds))
    elif r < .3:
        out += poly(top_quad(x + .08, x + .92, y + .44, y + .56, z), "#e9dfcb")
        out += flowers(x + .3, y + .26, z, rng) + bench(x + .55, y + .64, z) + flowers(x + .74, y + .8, z, rng)
    elif r < .3 + .3 * density:
        out += tree(x + rng.uniform(.35, .65), y + rng.uniform(.35, .65), z, rng.uniform(.6, .75), rng.choice(leaves), rng.choice(kinds))
    elif r < .3 + .45 * density:
        for px, py in ((.3, .32), (.72, .72)):
            out += tree(x + px, y + py, z, rng.uniform(.58, .7), rng.choice(leaves), rng.choice(kinds))
    elif rng.random() < .5:
        out += poly(top_quad(x + .46, x + .54, y + .04, y + .96, z), "#e9dfcb")
    return out


def lamp(x, y):
    sx, sy = Q(x, y)
    return (f'<path d="M{sx:.1f} {sy:.1f}v-12h3" stroke="#4b5563" stroke-width="1" fill="none"/>'
            f'<circle cx="{sx + 3:.1f}" cy="{sy - 11.4:.1f}" r="1.4" fill="#fde68a"/>')


def water_tank(x, y, z):
    sx, sy = Q(x, y, z)
    return (f'<path d="M{sx - 2.6:.1f} {sy:.1f}v-4.5M{sx + 2.6:.1f} {sy:.1f}v-4.5" stroke="#5b4636" stroke-width=".8"/>'
            f'<rect x="{sx - 3:.1f}" y="{sy - 11:.1f}" width="6" height="6.6" fill="#a8774f"/>'
            f'<rect x="{sx:.1f}" y="{sy - 11:.1f}" width="3" height="6.6" fill="#8a5f3f"/>'
            f'<ellipse cx="{sx:.1f}" cy="{sy - 4.4:.1f}" rx="3" ry="1.2" fill="#8a5f3f"/>'
            f'<path d="M{sx - 3.4:.1f} {sy - 10.8:.1f}L{sx:.1f} {sy - 15:.1f}L{sx + 3.4:.1f} {sy - 10.8:.1f}Z" fill="#6e4a32"/>'
            f'<path d="M{sx - 3:.1f} {sy - 8.6:.1f}h6M{sx - 3:.1f} {sy - 6.4:.1f}h6" stroke="#6e4a32" stroke-width=".5"/>')


def ac_unit(x, y, z):
    return box(x - .1, x + .1, y - .08, y + .08, z, z + 1.6, faces("#d4dae1", .3, .2))


# ---------- buildings ----------

def gable_roof(x0, x1, y0, y1, hw, rh, roof, wall, ridge_x, chimney=False):
    """Gabled roof on a box whose walls end at height hw."""
    o, ze, zt = .07, hw - .5, hw + rh
    xa, xb, ya, yb = x0 - o, x1 + o, y0 - o, y1 + o
    tiles = shade(roof, -.14)
    if ridge_x:
        ym = (y0 + y1) / 2
        out = poly([Q(xa, ya, ze), Q(xb, ya, ze), Q(xb, ym, zt), Q(xa, ym, zt)], shade(roof, .2))
        if chimney:
            cx = x0 + .58 * (x1 - x0)
            out += box(cx, cx + .13, ym - .26, ym - .13, hw + 1, zt + 2.4, faces("#a65a3e", .25, .15))
        out += poly([Q(x1, y0, hw), Q(x1, y1, hw), Q(x1, ym, zt - .4)], shade(wall, -.14))
        out += poly([Q(xa, ym, zt), Q(xb, ym, zt), Q(xb, yb, ze), Q(xa, yb, ze)], roof)
        for t in (.34, .67):
            out += line(Q(xa, ym + (yb - ym) * t, zt + (ze - zt) * t), Q(xb, ym + (yb - ym) * t, zt + (ze - zt) * t), tiles, .6)
        return out + line(Q(xa, ym, zt), Q(xb, ym, zt), shade(roof, .4), 1.1)
    xm = (x0 + x1) / 2
    out = poly([Q(x0, y1, hw), Q(x1, y1, hw), Q(xm, y1, zt - .4)], wall)
    out += poly([Q(xa, ya, ze), Q(xa, yb, ze), Q(xm, yb, zt), Q(xm, ya, zt)], shade(roof, .18))
    out += poly([Q(xm, ya, zt), Q(xm, yb, zt), Q(xb, yb, ze), Q(xb, ya, ze)], shade(roof, -.1))
    for t in (.34, .67):
        out += line(Q(xm + (xb - xm) * t, ya, zt + (ze - zt) * t), Q(xm + (xb - xm) * t, yb, zt + (ze - zt) * t), tiles, .6)
    if chimney:
        cx = xm + .14
        out += box(cx, cx + .12, y0 + .2, y0 + .33, hw + 1, zt + 1.6, faces("#a65a3e", .25, .15))
    return out + line(Q(xm, ya, zt), Q(xm, yb, zt), shade(roof, .4), 1.1)


def hip_roof(x0, x1, y0, y1, z, rh, color, o=.12):
    """Hipped roof: four slopes up to a short ridge along the longer side."""
    xa, xb, ya, yb = x0 - o, x1 + o, y0 - o, y1 + o
    ze, zt = z - .4, z + rh
    w, d = xb - xa, yb - ya
    lt, dk = shade(color, .22), shade(color, -.18)
    if w >= d:
        r0, r1 = Q(xa + d / 2, (ya + yb) / 2, zt), Q(xb - d / 2, (ya + yb) / 2, zt)
        out = (poly([Q(xa, ya, ze), Q(xb, ya, ze), r1, r0], lt) + poly([Q(xa, ya, ze), r0, Q(xa, yb, ze)], lt) +
               poly([Q(xb, ya, ze), Q(xb, yb, ze), r1], dk) + poly([Q(xa, yb, ze), r0, r1, Q(xb, yb, ze)], color))
    else:
        r0, r1 = Q((xa + xb) / 2, ya + w / 2, zt), Q((xa + xb) / 2, yb - w / 2, zt)
        out = (poly([Q(xa, ya, ze), Q(xb, ya, ze), r0], lt) + poly([Q(xa, ya, ze), Q(xa, yb, ze), r1, r0], lt) +
               poly([Q(xb, ya, ze), Q(xb, yb, ze), r1, r0], dk) + poly([Q(xa, yb, ze), Q(xb, yb, ze), r1], color))
    return out + line(r0, r1, shade(color, .45), 1) + line(Q(xa, yb, ze), Q(xb, yb, ze), shade(color, -.35), .8)


def house(x0, x1, y0, y1, wall, roof, hw, rh, ridge_x, chimney, door="#8a5a3c"):
    out = box(x0, x1, y0, y1, 0, hw, faces(wall, .3, .14))
    z0, z1 = hw * .36, hw * .36 + 2.5
    out += glaze([fq(x0, x1, y1, .1, .32, z0, z1), fq(x0, x1, y1, .68, .9, z0, z1)],
                 [rq(x1, y0, y1, .18, .42, z0, z1), rq(x1, y0, y1, .58, .82, z0, z1)], "#9cc8e8", "#ffffff")
    out += poly(fq(x0, x1, y1, .42, .58, 0, 4.1), door)
    return out + gable_roof(x0, x1, y0, y1, hw, rh, roof, wall, ridge_x, chimney)


def tower(x0, x1, y0, y1, glass, h, rng, crown):
    tiers = ([(0, 0, h * .58), (.1, h * .58, h * .84), (.2, h * .84, h)] if h > 42 else [(0, 0, h * .72), (.12, h * .72, h)])
    out = ""
    for ins, za, zb in tiers:
        a, b, c, d = x0 + ins, x1 - ins, y0 + ins, y1 - ins
        out += box(a, b, c, d, za, zb, faces(glass, .45, .2))
        bf, br, z = [], [], za + 1.4
        while z + 1.3 < zb - .8:
            bf.append(fq(a, b, d, 0, 1, z, z + 1.3))
            br.append(rq(b, c, d, 0, 1, z, z + 1.3))
            z += 3
        out += multi(bf, shade(glass, .4), ' opacity=".6"') + multi(br, shade(glass, .2), ' opacity=".45"')
        out += "".join(line(Q(a + (b - a) * u, d, za), Q(a + (b - a) * u, d, zb), shade(glass, -.25), .5, ' opacity=".5"')
                       for u in (.25, .5, .75))
        out += box(a - .02, b + .02, c - .02, d + .02, zb - .7, zb, faces(shade(glass, .65), .2, .15))
    a, b, c, d = x0 + tiers[-1][0], x1 - tiers[-1][0], y0 + tiers[-1][0], y1 - tiers[-1][0]
    cx, cy = (a + b) / 2, (c + d) / 2
    if crown == "spire":
        out += line(Q(cx, cy, h), Q(cx, cy, h + 16), "#64748b", 1.2)
        tip = Q(cx, cy, h + 16)
        out += (f'<circle cx="{tip[0]:.1f}" cy="{tip[1]:.1f}" r="1.6" fill="#ef4444">'
                f'<animate attributeName="opacity" values="1;.2;1" dur="{rng.uniform(1.3, 2):.1f}s" repeatCount="indefinite"/></circle>')
    elif crown == "helipad":
        px, py = Q(cx, cy, h)
        out += (f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="5.2" ry="2.6" fill="#4b5563" stroke="#fde047" stroke-width=".7"/>'
                f'<path d="M{px - 1.6:.1f} {py - 1:.1f}v2M{px + 1.6:.1f} {py - 1:.1f}v2M{px - 1.6:.1f} {py:.1f}h3.2" stroke="#fff" stroke-width=".7"/>')
    else:  # antenna cluster
        out += line(Q(cx - .08, cy, h), Q(cx - .08, cy, h + 9), "#64748b", .9) + line(Q(cx + .1, cy + .05, h), Q(cx + .1, cy + .05, h + 6), "#64748b", .9)
        out += box(cx - .15, cx + .15, cy - .12, cy + .12, h, h + 1.6, faces("#cbd5e1", .3, .2))
    return out


WALLS = ["#f6ead7", "#fbfbf8", "#e2ecf8", "#fde5d3", "#e6f1df", "#f3e3f0", "#fff4c7"]
ROOFS = ["#d4594a", "#a3623f", "#5d7183", "#4e8a5c", "#c98a3e", "#7c5fa8"]
SHOPWALLS = ["#fbfaf7", "#fdf0d5", "#e8f1f8", "#f3e8ff", "#fde2e2"]
SIGNS = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6", "#8b5cf6"]
BRICK = ["#c9774a", "#e3cfae", "#b7c3cf", "#d9b38c", "#a3b8a0"]
GLASS = ["#7fa9d9", "#78b7bd", "#a7b6c8", "#8da0d6"]


# ---------- ground, vehicles ----------

def ground(n, top, sides, asphalt, marking="#ffffff", depth=7, crossings=True, dashes=True):
    X, Y = extent(n)
    out = box(-M, X + M, -M, Y + M, -depth, 0, (top,) + tuple(sides))
    sts = streets(n)
    out += multi([[Q(-M, 4), Q(X + M, 4), Q(X + M, 4 + AW), Q(-M, 4 + AW)]] +
                 [[Q(a, -M), Q(b, -M), Q(b, Y + M), Q(a, Y + M)] for a, b in sts], asphalt)
    if dashes:
        dash = ' stroke-dasharray="4 4" opacity=".85"'
        out += line(Q(-M, 4 + AW / 2), Q(X + M, 4 + AW / 2), marking, 1, dash)
        out += "".join(line(Q((a + b) / 2, -M), Q((a + b) / 2, 4), marking, .8, dash) +
                       line(Q((a + b) / 2, 4 + AW), Q((a + b) / 2, Y + M), marking, .8, dash) for a, b in sts)
    if crossings:
        bars = []
        for a, b in sts:
            for y0 in (3.55, 4 + AW + .05):
                bars += [[Q(a + (b - a) * (k + .2) / 4, y0), Q(a + (b - a) * (k + .8) / 4, y0),
                          Q(a + (b - a) * (k + .8) / 4, y0 + .4), Q(a + (b - a) * (k + .2) / 4, y0 + .4)] for k in range(4)]
        out += multi(bars, marking, ' opacity=".9"')
    return out


CAR_COLORS = ["#ef4444", "#3b82f6", "#f8fafc", "#facc15", "#22c55e", "#64748b", "#f97316", "#0ea5e9"]


def car(color, along_x=True, truck=False):
    l = .44 if truck else .3
    lx, ly = (l, .13) if along_x else (.13, l)
    out = '<ellipse cx="0" cy="1.2" rx="4.5" ry="1.8" fill="#111827" opacity=".14"/>'
    out += box(-lx, lx, -ly, ly, .5, 3.6 if truck else 2.2, faces(color, .3, .2), q=D)
    if not truck:
        cab = (-lx * .55, lx * .3, -ly * .88, ly * .88) if along_x else (-lx * .88, lx * .88, -ly * .55, ly * .3)
        out += box(*cab, 2.2, 3.4, (shade(color, .35), "#334155", "#1e293b"), q=D)
    else:
        cab = (lx * .55, lx, -ly, ly) if along_x else (-lx, lx, ly * .55, ly)
        out += box(*cab, 3.6, 4.4, (shade(color, .3), "#334155", "#1e293b"), q=D)
    return out


def road_traffic(n, rng, speed=30, per_lane=7, cross=6, palette=CAR_COLORS, trucks=0.1):
    """(avenue cars, cross-street cars): the avenue layer sits between the two halves of the city."""
    X, Y = extent(n)
    vehicle_x = (lambda r: car(r.choice(palette), True, r.random() < trucks))
    vehicle_y = (lambda r: car(r.choice(palette), False, r.random() < trucks))
    avenue = (traffic((-M - .5, 4 + .2), (X + M + .5, 4 + .2), per_lane, speed, rng, vehicle_x) +
              traffic((X + M + .5, 4 + AW - .2), (-M - .5, 4 + AW - .2), per_lane, speed, rng, vehicle_x))
    side = ""
    for a, b in rng.sample(streets(n), min(cross, len(streets(n)))):
        lane = (a + b) / 2 + (.1 if rng.random() < .5 else -.1)
        ends = [(lane, -M - .5), (lane, Y + M + .5)]
        if lane < (a + b) / 2:
            ends.reverse()
        side += traffic(ends[0], ends[1], 1, speed * .8, rng, vehicle_y)
    return avenue, side


def lamps(n, rng):
    """(far-side lamps, near-side lamps) along the avenue."""
    X, _ = extent(n)
    far = "".join(lamp(x, 3.97) for x in [.8 + k * 2.6 for k in range(int(X / 2.6) + 1)] if x < X)
    near = "".join(lamp(x, 4 + AW + .03) for x in [2.1 + k * 2.6 for k in range(int(X / 2.6) + 1)] if x < X)
    return far, near


def rows_init():
    return [[] for _ in range(7)], [[] for _ in range(7)]


# ---------- shared by venice and medieval ----------

def segs(pairs, color, width, extra=""):
    """Many line segments as one path."""
    d = "".join(f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" for a, b in pairs)
    return f'<path d="{d}" stroke="{color}" stroke-width="{width}"{extra}/>'


def face_pts(x0, x1, y0, y1, front=True):
    """(u, z) on the front (+y) or right (+x) face of a box -> screen point."""
    if front:
        return lambda u, z: Q(x0 + (x1 - x0) * u, y1, z)
    return lambda u, z: Q(x1, y0 + (y1 - y0) * u, z)


def pointed(pt, u0, u1, z0, z1, ogee=False):
    """Gothic pointed-arch opening on a face; ogee adds the Venetian flame tip."""
    w, zs = u1 - u0, z0 + (z1 - z0) * .6
    h, um = z1 - zs, (u0 + u1) / 2
    top = [pt(u1 - w * .1, zs + h * .55), pt(um, z1), pt(u0 + w * .1, zs + h * .55)]
    if ogee:
        top[1:2] = [pt(um + w * .12, z1 - h * .1), pt(um, z1 + h * .45), pt(um - w * .12, z1 - h * .1)]
    return [pt(u0, z0), pt(u1, z0), pt(u1, zs)] + top + [pt(u0, zs)]


def round_arch(pt, u0, u1, z0, z1):
    """Opening with a round top on a face."""
    r, hz = (u1 - u0) / 2, (z1 - z0) * .3
    return [pt(u0, z0), pt(u1, z0)] + [pt(u0 + r + r * math.cos(a), z1 - hz + hz * math.sin(a)) for a in (k * math.pi / 6 for k in range(7))]


def landmarks(day_lots):
    """(busiest day, second-busiest day) as (week, weekday) keys, None where there are too few active days."""
    ranked = [(i, d) for i, d, c, _, _ in sorted(day_lots, key=lambda t: -t[2]) if c]
    return (ranked + [None, None])[:2]


def loop_birds(rng, k, xs, ys, color="#475569"):
    """Birds circling in loops inside the given screen box (kept clear of the stats corner)."""
    out = ""
    for _ in range(k):
        cx, cy, rx, ry, dur = rng.uniform(*xs), rng.uniform(*ys), rng.uniform(30, 60), rng.uniform(8, 16), rng.uniform(14, 22)
        out += tag(f'<g transform="translate({cx:.0f} {cy:.0f})">'
                f'<animateMotion path="M{-rx:.0f} 0A{rx:.0f} {ry:.0f} 0 1 1 {rx:.0f} 0A{rx:.0f} {ry:.0f} 0 1 1 {-rx:.0f} 0" '
                f'dur="{dur:.0f}s" begin="-{rng.uniform(0, dur):.0f}s" repeatCount="indefinite"/>'
                f'<path d="M-3.5 0Q-1.8 -2.4 0 0Q1.8 -2.4 3.5 0" fill="none" stroke="{color}" stroke-width="1">'
                '<animate attributeName="d" values="M-3.5 0Q-1.8 -2.4 0 0Q1.8 -2.4 3.5 0;M-3.5 -1Q-1.8 1 0 0Q1.8 1 3.5 -1;M-3.5 0Q-1.8 -2.4 0 0Q1.8 -2.4 3.5 0" '
                f'dur="{rng.uniform(.7, 1):.2f}s" repeatCount="indefinite"/></path></g>', "bird")
    return out


def slim(svg):
    """12.0 -> 12, to stay under the size budget."""
    return re.sub(r"(\d)\.0(?![\d])", r"\1", svg)
