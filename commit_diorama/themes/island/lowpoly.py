"""Low-poly: faceted terrain and triangle trees on a crystal rock, four seasons."""
import math
import random

from ...engine import card, mix, overlay, shade, W
from .common import (
    blossom, BLOSSOM, bob, build_cells, FLOWER, flowering, ground, leaf, leaf_density, P, particles,
    pick_pond, pine_green, poly, set_hemisphere, setview, slab, SNOW, SNOW_L, snow_p, SNOW_R,
    SOIL_DEFS, waterfall, world)


# ---------- low-poly ----------

LP_ROCK = ("#c3aee0", "#a690cc", "#8c76b5", "#735e9b")


def lp_tile(cell):
    i, j, z = cell["i"], cell["j"], cell["z"]
    top = shade(ground(cell["t"]), (cell["h"] - .5) * .08)
    if cell["snow"] == 2:
        top = SNOW
    a, b, c, d = i, i + 1, j, j + 1
    left, right = ("#f2c3a0", "#dca07a") if cell["snow"] < 2 else (SNOW_L, SNOW_R)
    t1, t2 = shade(top, .03 + (cell["h2"] - .5) * .04), shade(top, -.03)
    if cell["snow"] == 1:  # half melted: one facet still white
        t1 = SNOW
    hair = ' stroke="{}" stroke-width=".45" stroke-linejoin="round"'
    out = (poly([P(a, d, 0), P(b, d, 0), P(b, d, z), P(a, d, z)], left, hair.format(left)) +
           poly([P(b, c, 0), P(b, d, 0), P(b, d, z), P(b, c, z)], right, hair.format(right)) +
           poly([P(a, c, z), P(b, c, z), P(b, d, z)], t1, hair.format(t1)) +
           poly([P(a, c, z), P(b, d, z), P(a, d, z)], t2, hair.format(t2)))
    if cell.get("pond"):
        out += poly([P(i + .15, j + .15, z), P(i + .85, j + .15, z), P(i + .85, j + 1, z)], "#8fd3f0") + \
            poly([P(i + .15, j + .15, z), P(i + .85, j + 1, z), P(i + .15, j + 1, z)], "#6fc0e8")
    return out


def lp_trunk(x, y, k, th, color="#8a6446"):
    return poly([(x - 1.2 * k, y), (x, y + .3 * k), (x, y - th), (x - .6 * k, y - th)], shade(color, .1)) + \
        poly([(x, y + .3 * k), (x + 1.2 * k, y), (x + .6 * k, y - th), (x, y - th)], shade(color, -.22))


def lp_shadow(x, y, r):
    return poly([(x - r, y + .3 * r), (x + .2 * r, y - .2 * r), (x + 1.3 * r, y + .25 * r), (x + .1 * r, y + .7 * r)], "#3c2f5c", ' opacity=".14"')


def lp_round(x, y, k, cell, bloom=False):
    t, u = cell["t"], cell["u"]
    d = leaf_density(t)
    rng = random.Random(int(cell["h"] * 1e6))
    th = 8 * k
    out = [lp_shadow(x, y, 6 * k), lp_trunk(x, y, k, th)]
    if d < .6:
        for a in (-0.65, 0.0, 0.6):
            x1, y1 = x + math.sin(a) * 5 * k, y - th * .6 - math.cos(a) * 5 * k
            x2, y2 = x1 + math.sin(a * 1.6) * 3.4 * k, y1 - math.cos(a * 1.6) * 3.4 * k
            out.append(f'<polyline points="{x:.1f},{y - th * .6:.1f} {x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="#6e4f36" '
                       f'stroke-width="{.9 * k:.2f}" stroke-linejoin="bevel"/>')
            if cell["snow"] and d < .1:
                out.append(f'<line x1="{x1:.1f}" y1="{y1 - .5:.1f}" x2="{x2:.1f}" y2="{y2 - .5:.1f}" stroke="#fff" stroke-width="{.5 * k:.2f}"/>')
    if d > .04:
        c = leaf(t, u)
        if bloom and blossom(t) > .05:
            c = mix(c, BLOSSOM[0], min(1, blossom(t) * 1.4))
        R = (3.6 + 2.6 * d) * k
        cx, cy = x, y - th - R * .55
        verts = [(cx + R * (0.9 + .2 * rng.random()) * math.cos(math.radians(a)),
                  cy + R * (0.85 + .2 * rng.random()) * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
        light = (cx - .25 * R, cy - .25 * R)
        tones = [.22, .1, -.12, -.2, -.06, .16]
        for n in range(6):
            out.append(poly([light, verts[n], verts[(n + 1) % 6]], shade(c, tones[n])))
        if R > 4 * k:  # a smaller crown on top for the bigger trees
            r2, cy2 = R * .55, cy - R * .8
            v2 = [(cx + r2 * math.cos(math.radians(a)), cy2 + r2 * math.sin(math.radians(a))) for a in range(-90, 270, 72)]
            for n in range(5):
                out.append(poly([(cx - .2 * r2, cy2 - .2 * r2), v2[n], v2[(n + 1) % 5]], shade(c, (.26, .14, -.1, -.04, .2)[n])))
    return "".join(out)


def lp_pine(x, y, k, cell):
    g = shade(pine_green(cell["t"]), .08 + (cell["u"] - .5) * .1)
    snow = snow_p(cell["t"])
    out = [lp_shadow(x, y, 5 * k), lp_trunk(x, y, .8 * k, 3.2 * k, "#7a5a40")]
    base = y - 2.6 * k
    for w, lift in ((6.2, 0), (4.8, 4.6), (3.3, 9)):
        b, top, ww = base - lift * k, base - lift * k - 7.8 * k, w * k
        bm = (x, b + 1.2 * k)
        out.append(poly([(x, top), (x - ww, b), bm], shade(g, .16)) + poly([(x, top), bm, (x + ww, b)], shade(g, -.2)))
        if snow > .2:
            f = .48
            l, r, m = (x - ww * f, top + (b - top) * f), (x + ww * f, top + (b - top) * f), (x, top + (b - top) * f + .5 * k)
            op = f' opacity="{min(1, snow * 1.3):.2f}"'
            out.append(poly([(x, top), l, m], SNOW, op) + poly([(x, top), m, r], SNOW_R, op))
    return "".join(out)


def lp_shrub(x, y, k, cell):
    t = cell["t"]
    c = shade(pine_green(t), .14) if leaf_density(t) < .3 else leaf(t, cell["u"])
    R = 3 * k
    cx, cy = x, y - 2.2 * k
    v = [(cx + R * math.cos(math.radians(a)), cy + R * .8 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    out = lp_shadow(x, y, 3.4 * k)
    for n in range(6):
        out += poly([(cx - .3 * R, cy - .3 * R), v[n], v[(n + 1) % 6]], shade(c, (.2, .08, -.12, -.2, -.05, .14)[n]))
    if cell["snow"] and leaf_density(t) < .3:
        out += poly([v[5], v[0], v[1], (cx, cy - .2 * R)], SNOW)
    return out


def lp_flowers(x, y, k, cell):
    if flowering(cell["t"]) < .15:
        return ""
    rng = random.Random(int(cell["h2"] * 1e6))
    return "".join(poly([(fx, fy - 1.2 * k), (fx + 1.1 * k, fy + .6 * k), (fx - 1.1 * k, fy + .6 * k)], rng.choice(FLOWER))
                   for fx, fy in ((x + rng.uniform(-4, 4) * k, y + rng.uniform(-2, 1.2) * k) for _ in range(5)))


def lp_rock(x, y, k, cell):
    a, b, c, d = (x - 3 * k, y + .4 * k), (x - .4 * k, y - 3 * k), (x + 3 * k, y), (x + .2 * k, y + 1 * k)
    top = SNOW if cell["snow"] == 2 else LP_ROCK[0]
    return lp_shadow(x, y, 3.4 * k) + poly([a, b, d], top) + poly([b, c, d], LP_ROCK[2])


LOWPOLY = {"tile": lp_tile, "round": lp_round, "bloom": lambda x, y, k, c: lp_round(x, y, k, c, True),
           "pine": lp_pine, "shrub": lp_shrub, "flowers": lp_flowers, "rock": lp_rock}


def lp_clouds(rng, n=5):
    out = []
    for _ in range(n):
        y, s, d = rng.uniform(200, 330), rng.uniform(.8, 1.3), rng.uniform(80, 120)
        shape = (poly([(-30 * s, 6 * s), (-18 * s, -6 * s), (-4 * s, -12 * s), (12 * s, -8 * s), (26 * s, 0), (30 * s, 6 * s)], "#ffffff") +
                 poly([(-30 * s, 6 * s), (30 * s, 6 * s), (12 * s, -2 * s)], "#efeafc"))
        out.append(f'<g><animateTransform attributeName="transform" type="translate" values="-60 {y:.0f};{W + 60} {y:.0f}" '
                   f'dur="{d:.0f}s" begin="-{rng.uniform(0, d):.0f}s" repeatCount="indefinite"/>{shape}</g>')
    return "".join(out)


def render(weeks, info, hemisphere="north", seed=13):
    set_hemisphere(hemisphere)
    setview()
    rng = random.Random(seed)
    cells = build_cells(weeks)
    pond = pick_pond(cells)
    n = len(weeks)
    under = slab(n, rng, LP_ROCK, roots=False).replace('url(#soil)', "#f2c3a0").replace('url(#soil2)', "#dca07a")
    land = under + world(cells, LOWPOLY) + (waterfall(pond) if pond else "") + particles(cells, rng, "poly")
    body = lp_clouds(rng) + bob(land, 5, 6.5) + overlay(info, "#7f63c4")
    return card(body, ("#ffe8d6", "#e9e4ff"), SOIL_DEFS)
