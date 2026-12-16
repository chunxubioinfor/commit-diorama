"""Voxel: a blocky four-season island with cube trees, snow caps and a pixel waterfall."""
import random

from ...engine import card, faces, H, mix, overlay, shade, W
from .common import (
    block, blossom, BLOSSOM, bob, build_cells, depth, FLOWER, flowering, ground, leaf, leaf_density,
    P, particles, pick_pond, pine_green, plant, poly, set_hemisphere, setview, smooth, SNOW, SNOW_L,
    snow_p, SNOW_R, SOIL_DEFS)


# ---------- voxel world ----------

ZU = 6.0  # height of one voxel


def vox(i, j, z, q, color, zq=ZU, top=None):
    top_c, left, right = faces(color, .28, .18)
    return block(i, i + q, j, j + q, z, z + zq, (top or top_c, left, right))


def vox_cells(weeks):
    cells = build_cells(weeks)
    cmax = max([c["c"] for c in cells] + [1])
    for c in cells:
        c["z"] = ZU * (1 + (round(3 * (c["c"] / cmax) ** .55) if c["c"] else 0))
    return cells


def vox_tile(cell):
    i, j, z = cell["i"], cell["j"], cell["z"]
    snow = cell["snow"] == 2
    top = SNOW if snow else shade(ground(cell["t"]), (cell["h"] - .5) * .1)
    if cell["snow"] == 1:
        top = mix(top, SNOW, .45)
    dirt = faces("#a8774b", .3, .17)
    out = block(i, i + 1, j, j + 1, 0, z, (top, dirt[1], dirt[2]))
    band_l, band_r = (SNOW_L, SNOW_R) if snow else (shade(top, -.06), shade(top, -.2))
    steps = (2.2, 3.4, 1.8, 3.0)
    lpts = [P(i, j + 1, z), P(i + 1, j + 1, z)] + [P(i + 1 - k / 4 - dx, j + 1, z - steps[k]) for k in range(4) for dx in (0, .25)]
    rpts = [P(i + 1, j, z), P(i + 1, j + 1, z)] + [P(i + 1, j + 1 - k / 4 - dy, z - steps[3 - k]) for k in range(4) for dy in (0, .25)]
    out += poly(lpts, band_l) + poly(rpts, band_r)
    for p, q in ((.5, 0), (0, .5)):  # pixel texture on the grass top (two squares are enough to read)
        v = ((cell["h"] * 7 + p * 3 + q * 5) % 1 - .5) * .1
        out += poly([P(i + p, j + q, z), P(i + p + .5, j + q, z), P(i + p + .5, j + q + .5, z), P(i + p, j + q + .5, z)], shade(top, v))
    if cell.get("pond"):
        out += poly([P(i + .17, j + .17, z), P(i + .83, j + .17, z), P(i + .83, j + 1, z), P(i + .17, j + 1, z)], "#6ec3ea")
    return out


def vox_draw(voxels):
    """Sub-voxels (di, dj, dz, colour, top) sorted so nearer and higher ones paint last."""
    return "".join(v for _, v in sorted(voxels, key=lambda t: t[0]))


def vox_oak(cell, size):
    i, j, z, t = cell["i"], cell["j"], cell["z"], cell["t"]
    q = 1 / 3
    rng = random.Random(int(cell["h"] * 1e6))
    d = leaf_density(t)
    birch = cell["h3"] > .62
    tall = 2 + (size > 1.05)
    vs = []
    for k in range(tall):
        bark = "#e9e4da" if birch else "#86613f"
        vs.append(((1, 1, k), vox(i + q, j + q, z + k * ZU, q, bark)))
        if birch and k % 2 == 0:
            x, y = P(i + q * 1.3, j + q * 2, z + k * ZU + 2.5)
            vs.append(((1, 1, k + .01), f'<rect x="{x:.1f}" y="{y:.1f}" width="1.6" height="1" fill="#3b3b3b"/>'))
    if d < .25:  # bare: a crown of branch stubs, snow on top in winter
        top = SNOW if cell["snow"] else None
        for a, b, L in ((0, 1, tall - 1), (2, 1, tall - 1), (1, 0, tall), (1, 2, tall), (1, 1, tall), (0, 0, tall + .7), (2, 2, tall + .7)):
            vs.append(((a, b, L), vox(i + a * q, j + b * q, z + L * ZU, q, "#7a5636", ZU * .7, top)))
        return vox_draw(vs)
    bl = blossom(t) if cell["h3"] > .62 and not birch or cell["h3"] > .85 else 0
    layers = [[(a, b) for a in range(3) for b in range(3) if (a, b) != (1, 1)], [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)]]  # centre is hidden
    for L, cellset in enumerate(layers):
        for a, b in cellset:
            if rng.random() > .25 + .9 * d:
                continue
            c = leaf(t, cell["u"] + rng.uniform(-.25, .25))
            if bl > .05:
                c = mix(c, rng.choice(BLOSSOM), min(1, bl * 1.4))
            c = shade(c, rng.uniform(-.06, .06))
            vs.append(((a, b, tall + L), vox(i + a * q, j + b * q, z + (tall + L) * ZU, q, c)))
    return vox_draw(vs)


def vox_spruce(cell, size):
    i, j, z, t = cell["i"], cell["j"], cell["z"], cell["t"]
    q = 1 / 3
    g = pine_green(t)
    snowy = snow_p(t) > .3
    plan = [(0, [(1, 1)], "#6e4f36"), (1, [(a, b) for a in range(3) for b in range(3)], g),
            (2, [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)], g), (3, [(a, b) for a in range(3) for b in range(3) if (a + b) % 2 == 0], g),
            (4, [(1, 1)], g)]
    if size > 1.05:
        plan.insert(2, (1.9, [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)], g))
    filled = {(a, b, L) for L, cs, _ in plan for a, b in cs}
    vs = []
    for L, cs, col in plan:
        for a, b in cs:
            covered = any((a, b, L2) in filled for L2 in (L + 1, L + .9, L + 1.1))
            top = SNOW if snowy and not covered and col == g else None
            vs.append(((a, b, L), vox(i + a * q, j + b * q, z + L * ZU, q, shade(col, .05), top=top)))
    return vox_draw(vs)


def vox_shrub(cell, size):
    i, j, z, t = cell["i"], cell["j"], cell["z"], cell["t"]
    q = 1 / 3
    evergreen = leaf_density(t) < .3
    c = shade(pine_green(t), .15) if evergreen else leaf(t, cell["u"])
    top = SNOW if evergreen and cell["snow"] else None
    return vox_draw([((a, b, 0), vox(i + a * q, j + b * q, z, q, shade(c, (a - b) * .04), ZU * .8, top)) for a, b in ((0, 1), (1, 1), (1, 0))])


def vox_flowers(cell, size):
    if flowering(cell["t"]) < .15:
        return ""
    rng = random.Random(int(cell["h2"] * 1e6))
    i, j, z = cell["i"], cell["j"], cell["z"]
    out = []
    for _ in range(3):
        a, b = rng.uniform(.1, .75), rng.uniform(.1, .75)
        out.append(vox(i + a, j + b, z, .12, "#4f8a3c", 2.5) + vox(i + a, j + b, z + 2.5, .12, rng.choice(FLOWER), 1.6))
    return "".join(out)


def vox_rock(cell, size):
    i, j, z = cell["i"], cell["j"], cell["z"]
    if smooth(.72, .76, cell["t"]) * (1 - smooth(.84, .87, cell["t"])) > .5:  # pumpkin season
        return vox(i + .3, j + .3, z, .38, "#e8891c", ZU * .7) + vox(i + .45, j + .45, z + ZU * .7, .08, "#4f7a2c", 2)
    return vox(i + .3, j + .3, z, .34, "#9aa0a7", ZU * .55, SNOW if cell["snow"] == 2 else None)


def vox_world(cells):
    parts = []
    kinds = {"round": vox_oak, "bloom": vox_oak, "pine": vox_spruce, "shrub": vox_shrub, "flowers": vox_flowers, "rock": vox_rock}
    for cell in sorted(cells, key=depth):
        parts.append(vox_tile(cell))
        p = plant(cell)
        if p:
            parts.append(kinds[p[0]](cell, p[1]))
    return "".join(parts)


def vox_underside(n, rng):
    out = []
    tones = [("#a8774b", 0), ("#96683f", 0), ("#9aa0a7", 0), ("#878d95", 0), ("#767c84", 0)]
    for k in range(5, 0, -1):  # bottom layer first; each layer is a smaller stepped ring of rock
        z0, color = -k * 10.0, tones[k - 1][0]
        inset_j = k * .28
        for s in range(0, n, 3):
            cut = k * 3.6 + rng.uniform(0, 2.4)
            a, b = max(s, cut), min(s + 3, n - cut + rng.uniform(-1, 1))
            if b - a > .3:
                out.append(block(a, b, inset_j + rng.uniform(0, .3), 7 - inset_j - rng.uniform(0, .25), z0, z0 + 10, faces(color, .25, .2)))
    return "".join(out)


def vox_waterfall(cell):
    i, z = cell["i"], cell["z"]
    a, b = i + .17, i + .83
    xa, ya = P(a, 7, 0)
    xb, yb = P(b, 7, 0)
    out = [poly([P(a, 7, z), P(b, 7, z), P(b, 7, 0), P(a, 7, 0)], "#62b8e4"),
           poly([(xa, ya), (xb, yb), (xb, H + 10), (xa, H + 10)], "url(#fall)")]
    for f in (.25, .6):
        x0, y0 = P(a + (b - a) * f, 7, z)
        out.append(f'<path d="M{x0:.1f} {y0:.1f}L{x0:.1f} {H + 10}" fill="none" stroke="#e6f6fd" stroke-width="2.2" stroke-dasharray="3 7">'
                   f'<animate attributeName="stroke-dashoffset" values="10;0" dur=".6s" repeatCount="indefinite"/></path>')
    return "".join(out)


def vox_clouds(rng, n=4):
    out = []
    for _ in range(n):
        y, d = rng.uniform(190, 300), rng.uniform(80, 120)
        w = rng.choice((60, 80, 100))
        shape = (f'<rect x="0" y="0" width="{w}" height="12" fill="#ffffff"/><rect x="{w * .2:.0f}" y="-8" width="{w * .45:.0f}" height="8" fill="#ffffff"/>'
                 f'<rect x="0" y="12" width="{w}" height="4" fill="#e3ecf6"/>')
        out.append(f'<g opacity=".95"><animateTransform attributeName="transform" type="translate" values="-120 {y:.0f};{W + 20} {y:.0f}" '
                   f'dur="{d:.0f}s" begin="-{rng.uniform(0, d):.0f}s" repeatCount="indefinite"/>{shape}</g>')
    return "".join(out)


def render(weeks, info, hemisphere="north", seed=15):
    set_hemisphere(hemisphere)
    setview()
    rng = random.Random(seed)
    cells = vox_cells(weeks)
    pond = pick_pond(cells)
    n = len(weeks)
    land = vox_underside(n, rng) + vox_world(cells) + (vox_waterfall(pond) if pond else "") + particles(cells, rng, "vox")
    body = vox_clouds(rng) + bob(land, 4, 7) + overlay(info, "#4f9a35")
    return card(body, ("#bfe0fb", "#eaf4fd"), SOIL_DEFS)
