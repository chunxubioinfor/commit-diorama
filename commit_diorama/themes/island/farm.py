"""Farm: a seasonal farm island; crops follow the calendar, with barn, silo, windmill and animals."""
import random

from ...engine import card, clouds, faces, mix, overlay, shade
from .common import (
    block, bob, build_cells, circ, depth, interp, P, PAINT, paint_round, paint_tile, particles,
    plant, poly, prop, set_hemisphere, setview, smooth, SNOW, SNOW_L, snow_p, SNOW_R, SOIL_DEFS,
    STRATA_DEFS)


# ---------- seasonal farm island ----------

def farm_crop(cell):
    """Crop on a busy plot. Each plot sows and harvests on its own day, so the fields turn over gradually."""
    lv = cell["lv"]
    if not lv:
        return None
    t = cell["t"] + (cell["h3"] - .5) * .04
    if t < .17 or t > .93:
        return "greens" if lv >= 2 and cell["snow"] < 2 else None
    if t < .25:
        return "sprout"
    if t < .40:
        return "tulip" if lv >= 2 else "sprout"
    if t < .60:
        return ("sunflower" if cell["h2"] < .45 else "corn") if lv >= 3 else "lettuce"
    if t < .81:
        return "pumpkin" if lv >= 3 and cell["h2"] < .4 else "wheat"
    return "pumpkin" if lv == 4 and cell["h2"] < .3 else "stubble"


def stroke(d, col, w, extra=""):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w:.2f}" stroke-linecap="round"{extra}/>'


def f1(v):
    return f"{v:.1f}"


def crop_sprout(x, y, k, cell, rng):
    g = interp([(0.17, "#a7d062"), (0.30, "#6db446")], cell["t"])
    return stroke(f"M{f1(x)} {f1(y)}v{f1(-2.4 * k)}m0 {f1(.6 * k)}q{f1(-1.8 * k)} {f1(-.2 * k)} {f1(-2.4 * k)} {f1(-1.6 * k)}"
                  f"m{f1(2.4 * k)} {f1(1.4 * k)}q{f1(1.8 * k)} {f1(-.3 * k)} {f1(2.3 * k)} {f1(-1.7 * k)}", g, .8 * k)


def crop_tulip(x, y, k, cell, rng):
    c, top = rng.choice(["#e8484a", "#f4b63b", "#f07fae", "#fff4f0", "#b55fd1"]), y - 4.6 * k
    return (stroke(f"M{f1(x)} {f1(y)}V{f1(top)}M{f1(x)} {f1(y - 1.2 * k)}q{f1(-2 * k)} {f1(-1 * k)} {f1(-1.8 * k)} {f1(-3.2 * k)}", "#5b9a3e", .7 * k) +
            f'<path d="M{f1(x - 1.4 * k)} {f1(top - 2.6 * k)}q0 {f1(2.6 * k)} {f1(1.4 * k)} {f1(2.6 * k)}q{f1(1.4 * k)} 0 {f1(1.4 * k)} {f1(-2.6 * k)}'
            f'l{f1(-.7 * k)} {f1(.8 * k)}l{f1(-.7 * k)} {f1(-1 * k)}l{f1(-.7 * k)} {f1(1 * k)}Z" fill="{c}" stroke="{shade(c, -.25)}" stroke-width=".3"/>')


def crop_lettuce(x, y, k, cell, rng):
    c = interp([(0.40, "#9fd36a"), (0.60, "#86c25a")], cell["t"])
    return (circ(x + .5 * k, y - 1.2 * k, 2 * k, shade(c, -.22)) + circ(x, y - 1.6 * k, 1.8 * k, c) +
            circ(x - .6 * k, y - 2.2 * k, .9 * k, shade(c, .3)))


def crop_corn(x, y, k, cell, rng):
    g, h = mix("#5aa140", "#c9b26a", smooth(.55, .66, cell["t"])), 13 * k
    out = stroke(f"M{f1(x)} {f1(y)}V{f1(y - h)}M{f1(x)} {f1(y - .35 * h)}q{f1(-3 * k)} {f1(-.5 * k)} {f1(-4.5 * k)} {f1(1.5 * k)}"
                 f"M{f1(x)} {f1(y - .55 * h)}q{f1(3 * k)} {f1(-.6 * k)} {f1(4.5 * k)} {f1(1.3 * k)}"
                 f"M{f1(x)} {f1(y - .78 * h)}q{f1(-3 * k)} {f1(-.5 * k)} {f1(-4 * k)} {f1(1.2 * k)}", g, .9 * k)
    out += stroke(f"M{f1(x)} {f1(y - h)}l{f1(-1.2 * k)} {f1(-2.2 * k)}M{f1(x)} {f1(y - h)}l{f1(1.1 * k)} {f1(-2.4 * k)}M{f1(x)} {f1(y - h)}v{f1(-2.6 * k)}",
                  "#e2b84a", .6 * k)
    if cell["lv"] == 4 or rng.random() < .4:
        out += (f'<ellipse cx="{f1(x + 1.1 * k)}" cy="{f1(y - .5 * h)}" rx="{f1(.95 * k)}" ry="{f1(2.1 * k)}" fill="#f2c94c"/>' +
                stroke(f"M{f1(x + .2 * k)} {f1(y - .5 * h + 2 * k)}q{f1(.4 * k)} {f1(-2.6 * k)} {f1(1.6 * k)} {f1(-4 * k)}", g, .7 * k))
    return out


def crop_sunflower(x, y, k, cell, rng):
    hy = y - 14 * k
    return (stroke(f"M{f1(x)} {f1(y)}V{f1(hy)}", "#5b9a3e", 1 * k) +
            f'<ellipse cx="{f1(x - 2 * k)}" cy="{f1(y - 6 * k)}" rx="{f1(2 * k)}" ry="{f1(1 * k)}" fill="#5f9e42"/>'
            f'<ellipse cx="{f1(x + 2 * k)}" cy="{f1(y - 8.5 * k)}" rx="{f1(2 * k)}" ry="{f1(1 * k)}" fill="#4f8b37"/>'
            f'<ellipse cx="{f1(x)}" cy="{f1(hy)}" rx="{f1(3.2 * k)}" ry="{f1(2.9 * k)}" fill="#f7c531" stroke="#e09d1f" stroke-width=".4" '
            f'stroke-dasharray="{f1(1.1 * k)} {f1(.5 * k)}"/>'
            f'<ellipse cx="{f1(x + .2 * k)}" cy="{f1(hy + .1 * k)}" rx="{f1(1.5 * k)}" ry="{f1(1.4 * k)}" fill="#6b4226"/>')


def crop_wheat(x, y, k, cell, rng):
    t = cell["t"]
    c = mix(mix("#8cc157", "#e7c35b", smooth(.60, .70, t)), "#d8a443", smooth(.74, .80, t))
    stalks, heads = [], []
    for dx, h in ((-1.3, 7), (0, 8.2), (1.3, 7.2)):
        tx, ty = x + dx * 1.6 * k, y - h * k
        stalks.append(f"M{f1(x + dx * k)} {f1(y)}L{f1(tx)} {f1(ty)}")
        heads.append(f"M{f1(tx)} {f1(ty)}l{f1(dx * .3 * k)} {f1(-2.6 * k)}")
    return stroke("".join(stalks), shade(c, -.12), .5 * k) + stroke("".join(heads), c, 1.7 * k)


def crop_pumpkin(x, y, k, cell, rng):
    c = mix("#a8c24e", "#ec8a2c", smooth(.60, .68, cell["t"]))
    return (f'<ellipse cx="{f1(x - 2.8 * k)}" cy="{f1(y - .5 * k)}" rx="{f1(1.7 * k)}" ry="{f1(.9 * k)}" fill="#5c9a3f"/>'
            f'<ellipse cx="{f1(x)}" cy="{f1(y - 1.8 * k)}" rx="{f1(2.7 * k)}" ry="{f1(2 * k)}" fill="{c}" stroke="{shade(c, -.2)}" stroke-width=".4"/>' +
            stroke(f"M{f1(x - 1 * k)} {f1(y - 3.6 * k)}q{f1(-.8 * k)} {f1(1.8 * k)} 0 {f1(3.6 * k)}M{f1(x + 1 * k)} {f1(y - 3.6 * k)}q{f1(.8 * k)} {f1(1.8 * k)} 0 {f1(3.6 * k)}",
                   shade(c, -.2), .4) +
            stroke(f"M{f1(x)} {f1(y - 3.6 * k)}l{f1(.4 * k)} {f1(-1 * k)}", "#5f7a2e", .8 * k))


def crop_greens(x, y, k, cell, rng):
    c = "#5f8f7a"
    out = "".join(circ(x + dx * k, y - 1.3 * k + dy * k, 1.3 * k, shade(c, -.15)) for dx, dy in ((-1.3, .2), (1.3, .3), (0, -.9)))
    out += circ(x, y - 1.6 * k, 1 * k, shade(c, .2))
    if cell["snow"]:
        out += f'<ellipse cx="{f1(x)}" cy="{f1(y - 2.4 * k)}" rx="{f1(1.6 * k)}" ry="{f1(.6 * k)}" fill="{SNOW}"/>'
    return out


def crop_stubble(x, y, k, cell, rng):
    return stroke(f"M{f1(x - 1.2 * k)} {f1(y)}l{f1(-.3 * k)} {f1(-1.6 * k)}M{f1(x)} {f1(y)}v{f1(-1.9 * k)}M{f1(x + 1.2 * k)} {f1(y)}l{f1(.3 * k)} {f1(-1.5 * k)}",
                  "#cfa65a", .5 * k)


CROPS = {"sprout": crop_sprout, "tulip": crop_tulip, "lettuce": crop_lettuce, "corn": crop_corn, "sunflower": crop_sunflower,
         "wheat": crop_wheat, "pumpkin": crop_pumpkin, "greens": crop_greens, "stubble": crop_stubble}
ROWS = [(a, b) for b in (.3, .7) for a in (.2, .5, .8)]


def crops(cell, kind):
    rng = random.Random(int(cell["h"] * 1e6) + 7)
    k = .62 + .12 * cell["lv"]
    spots = ROWS if cell["lv"] >= 2 or kind in ("wheat", "stubble", "sprout") else ROWS[3:]
    if kind in ("pumpkin", "sunflower", "corn"):
        spots = spots[::2]  # big plants, fewer of them
    pts = sorted((P(cell["i"] + a + (rng.random() - .5) * .08, cell["j"] + b, cell["z"]) for a, b in spots), key=lambda p: p[1])
    return "".join(CROPS[kind](x, y, k, cell, rng) for x, y in pts)


def farm_tile(cell):
    i, j, z = cell["i"], cell["j"], cell["z"]
    if not cell["c"] and not cell.get("yard"):
        return paint_tile(cell)
    if cell.get("yard"):
        top = shade("#dcbd8c", (cell["h"] - .5) * .08)
        if cell["snow"] == 2:
            top = shade(SNOW, -.03)
    else:  # tilled plot with two furrows, or the same under snow
        top = shade("#8e5e3e", (cell["h"] - .5) * .1)
        if cell["snow"] == 2:
            top = shade(SNOW, -cell["h3"] * .035)
    band = (top, SNOW_L, SNOW_R) if cell["snow"] == 2 else (top, shade(top, -.08), shade(top, -.2))
    out = (block(i, i + 1, j, j + 1, 0, z - 2.4, faces("#c49167", .3, .15)) +
           block(i, i + 1, j, j + 1, z - 2.4, z, band, "", f' stroke="{top}" stroke-width=".5" stroke-linejoin="round"'))
    if cell["c"] and not cell.get("yard"):
        dark, lite = shade(top, -.22), shade(top, .14)
        rows = "".join(f"M{f1(P(i + .08, j + b, z)[0])} {f1(P(i + .08, j + b, z)[1])}L{f1(P(i + .92, j + b, z)[0])} {f1(P(i + .92, j + b, z)[1])}" for b in (.3, .7))
        ridge = "".join(f"M{f1(P(i + .08, j + b, z)[0])} {f1(P(i + .08, j + b, z)[1])}L{f1(P(i + .92, j + b, z)[0])} {f1(P(i + .92, j + b, z)[1])}" for b in (.42, .82))
        out += stroke(rows, dark, 1.1) + stroke(ridge, lite, .6)
    if cell["snow"] == 1:
        rng = random.Random(int(cell["h3"] * 1e6))
        for _ in range(2 + round(3 * snow_p(cell["t"]))):
            x, y = P(i + rng.uniform(.25, .75), j + rng.uniform(.25, .75), z)
            r = rng.uniform(1.6, 3.2) * (.6 + snow_p(cell["t"]))
            out += f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(r)}" ry="{f1(r * .48)}" fill="{SNOW}" opacity=".95"/>'
    return out


def fence(cell, side):
    """Rail fence along the island's front (side 'front') or right end (side 'end') of a cell."""
    i, j, z = cell["i"], cell["j"], cell["z"]
    a, b = ((i, j + 1), (i + 1, j + 1)) if side == "front" else ((i + 1, j), (i + 1, j + 1))
    (x0, y0), (x1, y1) = P(*a, z), P(*b, z)
    out = stroke(f"M{f1(x0)} {f1(y0 - 2.4)}L{f1(x1)} {f1(y1 - 2.4)}M{f1(x0)} {f1(y0 - 4.6)}L{f1(x1)} {f1(y1 - 4.6)}", "#b08a5f", .8)
    out += stroke(f"M{f1(x0)} {f1(y0 + .4)}V{f1(y0 - 5.8)}", "#86643f", 1.3)
    if cell["snow"] == 2:
        out += circ(x0, y0 - 6, .9, SNOW)
    return out


# farm buildings: footprint is weeks a..b by weekdays c..d, standing at height z

def gable(a, b, c, d, z, hw, hr, wall, roof, o=.12):
    """Walls plus a gable roof whose ridge runs along the weeks; the gable end faces right."""
    m = (c + d) / 2
    return (block(a, b, c, d, z, z + hw, faces(wall, .2, .14)) +
            poly([P(a - o, c - o, z + hw - .8), P(b, c - o, z + hw - .8), P(b, m, z + hr), P(a - o, m, z + hr)], shade(roof, .16)) +
            poly([P(b, c, z + hw), P(b, d, z + hw), P(b, m, z + hr)], shade(wall, -.14)) +
            poly([P(a - o, d + o, z + hw - .8), P(b + o, d + o, z + hw - .8), P(b + o, m, z + hr), P(a - o, m, z + hr)], roof) +
            poly([P(b + o, d + o, z + hw - .8), P(b + o, m, z + hr), P(b + o, m, z + hr - 1.3), P(b + o, d + o, z + hw - 2.1)], shade(roof, -.3)))


def face_rect(a0, a1, j, z0, z1, fill, extra=""):
    """Rectangle on the front (weekday j) face, weeks a0..a1, heights z0..z1."""
    return poly([P(a0, j, z0), P(a1, j, z0), P(a1, j, z1), P(a0, j, z1)], fill, extra)


def b_barn(i, j, w, d, cell):
    a, b, c, dd, z = i + .08, i + w - .08, j + .12, j + d - .08, cell["z"]
    out = gable(a, b, c, dd, z, 12, 22, "#c2453a", "#5d6170")
    da, db = a + (b - a) * .3, a + (b - a) * .7
    out += face_rect(da, db, dd, z, z + 8.5, "#8f2f27", ' stroke="#fff" stroke-width=".8"')
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = P(da, dd, z), P(db, dd, z), P(db, dd, z + 8.5), P(da, dd, z + 8.5)
    out += stroke(f"M{f1(x0)} {f1(y0)}L{f1(x2)} {f1(y2)}M{f1(x1)} {f1(y1)}L{f1(x3)} {f1(y3)}M{f1((x0 + x1) / 2)} {f1((y0 + y1) / 2)}L{f1((x2 + x3) / 2)} {f1((y2 + y3) / 2)}", "#fff", .7)
    m = (c + dd) / 2
    out += poly([P(b, m - .16, z + 13), P(b, m + .16, z + 13), P(b, m + .16, z + 17), P(b, m - .16, z + 17)], "#fbf3e4")
    return out


def b_house(i, j, w, d, cell, smoke=1.0):
    a, b, c, dd, z = i + .14, i + w - .14, j + .2, j + d - .14, cell["z"]
    m = (c + dd) / 2
    out = block(a + .3, a + .48, m - .25, m - .08, z + 10, z + 20, faces("#a65a43", .15, .15))  # chimney behind the ridge
    out += gable(a, b, c, dd, z, 10, 19, "#f2e2c2", "#c8643f")
    out += face_rect(a + .4, a + .62, dd, z, z + 6.5, "#7a4a2e")
    for f in (.16, .78):
        out += face_rect(a + f, a + f + .16, dd, z + 3.4, z + 7, "#ffe7a6", ' stroke="#fff" stroke-width=".7"')
    out += poly([P(b, m - .14, z + 3.5), P(b, m + .14, z + 3.5), P(b, m + .14, z + 7), P(b, m - .14, z + 7)], "#ffe7a6", ' stroke="#fff" stroke-width=".6"')
    sx, sy = P(a + .39, m - .16, z + 21)
    for q in range(2 + round(3 * smoke)):  # more smoke on colder days
        d_ = 3.6
        out += (f'<circle cx="{f1(sx)}" cy="{f1(sy)}" r="2" fill="#f4f4f4" opacity="0"><animate attributeName="cy" values="{f1(sy)};{f1(sy - 16)}" dur="{d_}s" '
                f'begin="-{q * d_ / 3:.1f}s" repeatCount="indefinite"/><animate attributeName="r" values="1.4;3.6" dur="{d_}s" begin="-{q * d_ / 3:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;.8;0" dur="{d_}s" begin="-{q * d_ / 3:.1f}s" repeatCount="indefinite"/></circle>')
    return out


def b_silo(i, j, w, d, cell):
    x, y = P(i + .5, j + .5, cell["z"])
    r, h = 6.5, 30
    bands = "".join(f'<path d="M{f1(x - r)} {f1(y - q)}A{r} {r * .45:.2f} 0 0 0 {f1(x + r)} {f1(y - q)}" fill="none" stroke="#7d8da0" stroke-width=".5"/>' for q in (8, 16, 24))
    return (f'<ellipse cx="{f1(x + 2)}" cy="{f1(y + 1)}" rx="{r + 2}" ry="{(r + 2) * .45:.1f}" fill="#3d3a1c" opacity=".2"/>'
            f'<path d="M{f1(x - r)} {f1(y)}V{f1(y - h)}H{f1(x + r)}V{f1(y)}A{r} {r * .45:.2f} 0 0 1 {f1(x - r)} {f1(y)}Z" fill="url(#silo)"/>' + bands +
            f'<path d="M{f1(x - r)} {f1(y - h)}A{r} {r * 1.05:.2f} 0 0 1 {f1(x + r)} {f1(y - h)}A{r} {r * .45:.2f} 0 0 1 {f1(x - r)} {f1(y - h)}Z" fill="#c9d3dd" stroke="#8a99aa" stroke-width=".5"/>')


def b_windmill(i, j, w, d, cell):
    x, y = P(i + .5, j + .55, cell["z"])
    h, hub = 26, (x, y - 27)
    blades = "".join(f'<g transform="rotate({a} {f1(hub[0])} {f1(hub[1])})"><path d="M{f1(hub[0])} {f1(hub[1])}V{f1(hub[1] - 17)}" stroke="#7a5a3e" stroke-width="1"/>'
                     f'<rect x="{f1(hub[0] + .5)}" y="{f1(hub[1] - 17)}" width="3.6" height="13" fill="#fbf4e6" stroke="#9c7b58" stroke-width=".45"/></g>' for a in (0, 90, 180, 270))
    return (f'<ellipse cx="{f1(x + 2)}" cy="{f1(y + 1)}" rx="9" ry="3.6" fill="#3d3a1c" opacity=".2"/>' +
            poly([(x - 6.5, y), (x, y + 2), (x, y - h), (x - 3.8, y - h + .6)], "#efe6d6") +
            poly([(x, y + 2), (x + 6.5, y), (x + 3.8, y - h + .6), (x, y - h)], "#d3c6b0") +
            poly([(x - 1.6, y + 1), (x + .4, y + 1.6), (x + .4, y - 4.6), (x - 1.6, y - 4.8)], "#7a5a3e") +
            poly([(x - 4.6, y - h + .6), (x + 4.6, y - h + .6), (x, y - h - 6)], "#9a5b3f") +
            f'<g><animateTransform attributeName="transform" type="rotate" values="0 {f1(hub[0])} {f1(hub[1])};360 {f1(hub[0])} {f1(hub[1])}" '
            f'dur="9s" repeatCount="indefinite"/>{blades}</g>' + circ(*hub, 1.6, "#6b4a32"))


def b_pond(i, j, w, d, cell):
    z = cell["z"]
    out = poly([P(i + .2, j + .18, z), P(i + w - .2, j + .12, z), P(i + w - .1, j + .6, z), P(i + w - .3, j + .9, z), P(i + .3, j + .88, z), P(i + .1, j + .5, z)],
               "url(#pond)", ' stroke="#e8d9b3" stroke-width="1.2" stroke-linejoin="round"')
    x, y = P(i + w / 2, j + .5, z)
    out += (f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="2" ry="1" fill="none" stroke="#fff" stroke-width=".6">'
            '<animate attributeName="rx" values="1;8" dur="2.8s" repeatCount="indefinite"/><animate attributeName="ry" values=".5;3.4" dur="2.8s" repeatCount="indefinite"/>'
            '<animate attributeName="opacity" values=".9;0" dur="2.8s" repeatCount="indefinite"/></ellipse>')
    rx, ry = P(i + .25, j + .8, z)
    out += stroke(f"M{f1(rx)} {f1(ry)}l-.6 -5M{f1(rx + 1.4)} {f1(ry)}l.3 -6M{f1(rx + 2.6)} {f1(ry + .3)}l.9 -4.4", "#5f8a3a", .7)
    if snow_p(cell["t"]) < .5:  # a duck paddling about
        dx, dy = P(i + w * .62, j + .45, z)
        out += (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;-7 1.5;0 0" dur="11s" repeatCount="indefinite"/>'
                f'<ellipse cx="{f1(dx)}" cy="{f1(dy)}" rx="2.2" ry="1.3" fill="#fff" stroke="#d6cdbd" stroke-width=".3"/>'
                f'{circ(dx - 1.8, dy - 1.4, .9, "#fff")}<path d="M{f1(dx - 2.6)} {f1(dy - 1.4)}l-1 .3l1 .3Z" fill="#f2a33a"/></g>')
    return out


def b_coop(i, j, w, d, cell):
    a, b, c, dd, z = i + .2, i + .8, j + .25, j + .8, cell["z"]
    out = gable(a, b, c, dd, z, 5, 9, "#ead2a2", "#b5533c", .08)
    out += face_rect(a + .22, a + .38, dd, z, z + 3, "#6b4a32")
    (x0, y0), (x1, y1) = P(a + .3, dd, z + .3), P(a + .3, dd + .3, z - 2.4)
    return out + stroke(f"M{f1(x0)} {f1(y0)}L{f1(x1)} {f1(y1)}", "#a9845c", 1.4)


BUILDINGS = {"barn": (b_barn, 2, 2), "house": (b_house, 2, 2), "silo": (b_silo, 1, 1), "windmill": (b_windmill, 1, 1),
             "pond": (b_pond, 2, 1), "coop": (b_coop, 1, 1)}


def chicken(x, y, rng):
    d = rng.uniform(1.6, 3.2)
    return (f'<g><animateTransform attributeName="transform" type="rotate" values="0 {f1(x)} {f1(y)};16 {f1(x)} {f1(y)};0 {f1(x)} {f1(y)};0 {f1(x)} {f1(y)}" '
            f'keyTimes="0;0.12;0.24;1" dur="{d:.1f}s" begin="-{rng.uniform(0, d):.1f}s" repeatCount="indefinite"/>'
            f'<ellipse cx="{f1(x)}" cy="{f1(y - 1.2)}" rx="1.7" ry="1.25" fill="#fff" stroke="#d8cdbd" stroke-width=".3"/>'
            f'{circ(x + 1.3, y - 2.4, .85, "#fff")}{circ(x + 1.4, y - 3.2, .45, "#e5483b")}'
            f'<path d="M{f1(x + 2.1)} {f1(y - 2.5)}l.8 .2l-.8 .3Z" fill="#f2a33a"/></g>')


def cow(x, y, rng):
    d = rng.uniform(10, 15)
    legs = "".join(f"M{f1(x + dx)} {f1(y - 1)}v2" for dx in (-2.6, -1.2, 1.4, 2.6))
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;2.6 1;0 0" keyTimes="0;0.5;1" calcMode="spline" '
            f'keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="{d:.1f}s" begin="-{rng.uniform(0, d):.1f}s" repeatCount="indefinite"/>'
            f'<ellipse cx="{f1(x + 1)}" cy="{f1(y + 1)}" rx="4.6" ry="1.6" fill="#3d3a1c" opacity=".2"/>' + stroke(legs, "#5b5149", .9) +
            f'<ellipse cx="{f1(x)}" cy="{f1(y - 2.6)}" rx="4" ry="2.4" fill="#fbfaf6" stroke="#cfc8bc" stroke-width=".3"/>'
            f'<ellipse cx="{f1(x - 1.2)}" cy="{f1(y - 3)}" rx="1.4" ry="1" fill="#3f3a36"/><ellipse cx="{f1(x + 1.6)}" cy="{f1(y - 2)}" rx="1" ry=".8" fill="#3f3a36"/>'
            f'<ellipse cx="{f1(x + 4.2)}" cy="{f1(y - 3.6)}" rx="1.5" ry="1.3" fill="#3f3a36"/>{circ(x + 5, y - 3.1, .6, "#e9a9a0")}</g>')


def farmstead(cells, n):
    """Put the farm buildings on quiet lots around the quietest stretch of the year; whatever doesn't fit is skipped."""
    grid = {(c["i"], c["j"]): c for c in cells}
    quiet = lambda i, j: (i, j) in grid and not grid[(i, j)]["c"]
    taken = lambda i, j: (i, j) in grid and "lot" in grid[(i, j)]
    width = min(10, n)
    score = [sum(quiet(ii, j) for ii in range(i, i + width) for j in range(7)) for i in range(n - width + 1)]
    centre = score.index(max(score)) + width / 2
    spots = sorted(((i, j) for i in range(n) for j in range(7)), key=lambda p: abs(p[0] + .5 - centre) + .35 * p[1])
    placed = []
    for name, (_, w, d) in BUILDINGS.items():
        for i, j in spots:
            fits = all(quiet(i + a, j + b) for a in range(w) for b in range(d))
            room = not any(taken(i + a, j + b) for a in range(-1, w + 1) for b in range(-1, d + 1))
            if fits and room:
                for a in range(w):
                    for b in range(d):
                        grid[(i + a, j + b)]["lot"] = name
                grid[(i + w - 1, j + d - 1)]["building"] = (name, i, j, w, d)  # drawn with its front-most cell
                placed.append((name, i, j, w, d))
                break
    for name, i, j, w, d in placed:  # trodden yard around the barn, house and coop
        if name in ("barn", "house", "coop"):
            for a in range(-1, w + 1):
                for b in range(d, d + 1):
                    if quiet(i + a, j + b) and not taken(i + a, j + b):
                        grid[(i + a, j + b)]["yard"] = True
    return placed


def farm_extras(cells, placed, rng):
    """Animals by the farm, a scarecrow in a field, apple trees and hay bales on quiet grass."""
    grid = {(c["i"], c["j"]): c for c in cells}
    near = lambda name: [grid[(i + a, j + b)] for nm, i, j, w, d in placed if nm == name
                         for a in range(-2, w + 2) for b in range(-1, d + 2) if (i + a, j + b) in grid]
    free = lambda c: not c["c"] and "lot" not in c and "extra" not in c
    for c in [c for c in near("coop") if free(c)][:3]:
        x, y = P(c["i"] + .5, c["j"] + .5, c["z"])
        c["extra"] = chicken(x - 3, y, rng) + chicken(x + 3, y + 1.5, rng)
    for c in [c for c in near("barn") if free(c) and not c.get("yard") and not c["snow"]][:2]:
        c["extra"] = cow(*P(c["i"] + .5, c["j"] + .55, c["z"]), rng)
    fields = [c for c in cells if c["lv"] >= 2 and .45 < c["t"] < .8 and c["j"] >= 4]
    if fields:
        rng.choice(fields)["extra"] = "scarecrow"
    for c in cells:
        if free(c) and c["h2"] > .9:
            c["extra"] = "apple" if c["h2"] > .93 else ("hay" if .6 < c["t"] < .78 else None)


def farm_world(cells, n):
    parts = []
    for cell in sorted(cells, key=depth):
        parts.append(farm_tile(cell))
        extra = cell.get("extra")
        x, y = P(cell["i"] + .5, cell["j"] + .5, cell["z"])
        if "building" in cell:
            name, i, j, w, d = cell["building"]
            fn = BUILDINGS[name][0]
            parts.append(fn(i, j, w, d, cell, snow_p(cell["t"])) if name == "house" else fn(i, j, w, d, cell))
        elif "lot" in cell:
            pass
        elif extra == "scarecrow":
            parts.append(crops(cell, farm_crop(cell)) + prop(9, cell))
        elif extra == "apple":
            parts.append(paint_round(x, y, .92, cell))
            if .55 < cell["t"] < .75:  # ripe apples
                r = random.Random(int(cell["h"] * 1e5))
                parts.append("".join(circ(x + r.uniform(-4.5, 4.5), y - 13 + r.uniform(-3, 3), .9, "#d9372e") for _ in range(6)))
        elif extra == "hay":
            parts.append(prop(8, cell))
        elif extra:
            parts.append(extra)
        else:
            kind = farm_crop(cell)
            if kind:
                parts.append(crops(cell, kind))
            elif not cell["c"]:
                p = plant(cell)
                if p and p[0] in ("flowers", "rock"):
                    parts.append(PAINT[p[0]](x, y, p[1], cell))
        if cell["j"] == 6:
            parts.append(fence(cell, "front"))
        if cell["i"] == n - 1:
            parts.append(fence(cell, "end"))
    return "".join(parts)


def balloon(rng):
    """A hot-air balloon drifting slowly across the empty sky on the left, clear of the stats corner."""
    stripes = "".join(f'<path d="M0 -26C{-12 + 8 * q:.1f} -26 {-12 + 8 * q:.1f} -4 0 0C{-9 + 6 * q:.1f} -6 {-9 + 6 * q:.1f} -24 0 -26Z" fill="{c}"/>'
                      for q, c in enumerate(["#f0a04b", "#fbe3b0", "#e5604a"]))
    return (f'<g><animateTransform attributeName="transform" type="translate" values="170 40;470 26;170 40" keyTimes="0;0.5;1" calcMode="spline" '
            f'keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="80s" repeatCount="indefinite"/>'
            f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="5s" repeatCount="indefinite"/>'
            f'<ellipse cx="0" cy="-15" rx="12" ry="13.5" fill="#e5604a"/>{stripes}'
            f'<path d="M-4 0L-2 6M4 0L2 6" stroke="#7a5a3e" stroke-width=".5"/><rect x="-2.6" y="6" width="5.2" height="3.6" rx=".6" fill="#9c6b3f"/></g></g>')


def farm_underside(n, rng):
    """Layered soil under the farm, with roots and a few carrots poking out of the bottom."""
    out = [block(0, n, 0, 7, -24, 0, ("#000", "url(#strataL)", "url(#strataR)"))]
    for i in range(1, n, 4):
        x, y = P(i + rng.uniform(0, 2), 7, -24)
        if rng.random() < .45:
            out.append(poly([(x - 1.6, y - .5), (x + 1.6, y - .5), (x + .2, y + 7)], "#ef8a32") +
                       stroke(f"M{f1(x - 1)} {f1(y + 1.8)}h1.4M{f1(x - .6)} {f1(y + 3.8)}h1", "#c9681f", .4))
        else:
            dx, ln = rng.uniform(-5, 5), rng.uniform(8, 16)
            out.append(stroke(f"M{f1(x)} {f1(y - .5)}q{f1(dx)} {f1(ln * .5)} {f1(dx * .3)} {f1(ln)}", "#6b4a2e", .9, ' opacity=".7"'))
    return "".join(out)


FARM_DEFS = ('<linearGradient id="silo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#dfe6ee"/><stop offset=".45" stop-color="#c3cfdb"/>'
             '<stop offset="1" stop-color="#8e9db0"/></linearGradient>')


def render(weeks, info, hemisphere="north", seed=12):
    set_hemisphere(hemisphere)
    setview()
    rng = random.Random(seed)
    cells = build_cells(weeks, 3, 7)  # flat fields: activity shows as crops, not as hills
    n = len(weeks)
    placed = farmstead(cells, n)
    farm_extras(cells, placed, rng)
    land = farm_underside(n, rng) + farm_world(cells, n) + particles(cells, rng, density=.7)
    body = clouds(rng, 4, (190, 330), 1.0) + balloon(rng) + bob(land, 4, 7) + overlay(info, "#c2692e")
    return card(body, ("#bfe2f7", "#fff1d8"), SOIL_DEFS + STRATA_DEFS + FARM_DEFS)
