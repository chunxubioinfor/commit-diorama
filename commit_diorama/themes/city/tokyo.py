"""Tokyo: narrow lanes, wooden houses, shops and sign towers; a pagoda on the busiest day, falling petals."""
import random

from ...engine import card, clouds, faces, overlay, shade, tag
from ...night import look, window_panes
from .common import (
    AW, board_clip, box, extent, fq, glaze, GREENS, ground, hip_roof, line, lots, M, multi, paint,
    park, poly, Q, rise, road_traffic, rows_init, rq, scale, SIGNS, tile, top_quad, windows)


# ---------- Tokyo neighbourhood ----------

def machiya(x0, x1, y0, y1, rng):
    """Two-storey wooden town house: slatted ground floor, plaster upper floor, tiled hip roof."""
    out = box(x0, x1, y0, y1, 0, 5, faces("#7a5238", .25, .15))
    out += "".join(line(Q(x0 + (x1 - x0) * u, y1, .3), Q(x0 + (x1 - x0) * u, y1, 4.6), "#4a3020", .6) for u in [k / 10 for k in range(1, 10)])
    out += poly([Q(x0 - .06, y1 + .16, 4.6), Q(x1 + .06, y1 + .16, 4.6), Q(x1 + .06, y1, 5.8), Q(x0 - .06, y1, 5.8)], "#4b5160")
    out += box(x0, x1, y0, y1, 5, 10, faces("#f4efe4", .2, .12))
    out += glaze([fq(x0, x1, y1, .2, .45, 6.4, 8.6), fq(x0, x1, y1, .58, .83, 6.4, 8.6)], [rq(x1, y0, y1, .3, .7, 6.4, 8.6)], "#8a6a4f")
    return out + hip_roof(x0, x1, y0, y1, 10, 4.2, "#4b5160")


def tokyo_shop(x0, x1, y0, y1, rng):
    wall = rng.choice(("#f7f3ea", "#efe6d6", "#f3ece4"))
    out = box(x0, x1, y0, y1, 0, 11, faces(wall, .25, .14))
    out += glaze([fq(x0, x1, y1, .06, .94, .4, 4.2)], [rq(x1, y0, y1, .08, .92, .4, 4.2)], "#6b5a49")
    cloth = rng.choice(("#2b4c7e", "#9b2d30", "#3f6b4a"))
    out += multi([fq(x0, x1, y1, .1 + k * .2, .27 + k * .2, 2.6, 4.2) for k in range(4)], cloth)
    f, r = windows(x0, x1, y0, y1, 6, 9.6, 2, 2, floor=4, win=2.4)
    out += glaze(f, r, "#a9cdea", "#ffffff")
    out += poly([Q(x0 - .05, y1 + .2, 4.6), Q(x1 + .05, y1 + .2, 4.6), Q(x1 + .05, y1, 5.6), Q(x0 - .05, y1, 5.6)], "#57534e")
    for u in (.12, .88):
        lx, ly = Q(x0 + (x1 - x0) * u, y1 + .18, 3.6)
        out += f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="1.6" ry="2.1" fill="#e2412d"/><path d="M{lx:.1f} {ly - 2.1:.1f}v-1.2" stroke="#3f3f46" stroke-width=".6"/>'
    out += box(x1 + .02, x1 + .16, y1 - .24, y1 - .04, 0, 4.4, ("#e5e7eb", rng.choice(("#dc2626", "#2563eb", "#f8fafc")), "#cbd5e1"))
    out += multi([rq(x1 + .16, y1 - .24, y1 - .04, .15, .85, 2.4, 3.6)], "#bfe3f5")
    return out + poly(top_quad(x0 + .06, x1 - .06, y0 + .06, y1 - .06, 11), shade(wall, -.12))


def apartment(x0, x1, y0, y1, h, rng):
    """Tiled mansion block with balconies and air-conditioner units."""
    wall = rng.choice(("#f2f1ec", "#ece5da", "#e6ebef"))
    out = box(x0, x1, y0, y1, 0, h, faces(wall, .25, .15))
    out += glaze([fq(x0, x1, y1, .1, .5, .4, 3.4)], [], "#4f6d8c")
    z = 4.2
    while z + 3 < h:
        out += glaze([fq(x0, x1, y1, .12, .45, z + .5, z + 2.9), fq(x0, x1, y1, .55, .88, z + .5, z + 2.9)],
                     [rq(x1, y0, y1, .3, .7, z + 1, z + 2.6)], "#8fb6d8")
        out += box(x0, x1, y1, y1 + .16, z, z + .45, faces("#d6d3cc", .3, .15))
        out += poly([Q(x0, y1 + .16, z + .45), Q(x1, y1 + .16, z + .45), Q(x1, y1 + .16, z + 1.9), Q(x0, y1 + .16, z + 1.9)],
                    "#dbeafe", ' opacity=".55" stroke="#9ca3af" stroke-width=".5"')
        if rng.random() < .5:
            out += box(x1 + .02, x1 + .12, y0 + .3, y0 + .5, z + .5, z + 2, faces("#f8fafc", .2, .2))
        z += 3.6
    return out + box(x0, x1, y0, y1, h, h + .6, faces(shade(wall, -.05), .2, .15))


def zakkyo(x0, x1, y0, y1, h, rng):
    """Narrow commercial building with vertical signboards, Shinjuku style but in daylight."""
    wall = rng.choice(("#e8e4f0", "#dfe8ee", "#f0e6dc"))
    out = box(x0, x1, y0, y1, 0, h, faces(wall, .3, .15))
    f, r = windows(x0, x1, y0, y1, 1, h - 1.5, 2, 2, floor=3.6, win=2.3, pad=.12)
    out += glaze(f, r, "#7ea6cc")
    sx = x1 + .04
    for k, col in enumerate(rng.sample(SIGNS, 2)):
        ya, yb = y1 - .1 - k * .34, y1 - .16 - k * .34
        z0, z1 = h * .25, h * .85
        out += poly([Q(sx, yb, z0), Q(sx + .1, yb, z0), Q(sx + .1, yb, z1), Q(sx, yb, z1)], col)
        out += poly([Q(sx + .1, yb - .06, z0), Q(sx + .1, yb, z0), Q(sx + .1, yb, z1), Q(sx + .1, yb - .06, z1)], shade(col, -.2))
        out += "".join(poly([Q(sx + .02, yb, z), Q(sx + .08, yb, z), Q(sx + .08, yb, z + 1.4), Q(sx + .02, yb, z + 1.4)], "#ffffff", ' opacity=".9"')
                       for z in [z0 + 1 + 2.6 * m for m in range(int((z1 - z0 - 1) / 2.6))])
    return out + poly(top_quad(x0 + .05, x1 - .05, y0 + .05, y1 - .05, h), shade(wall, -.12))


def pagoda(x, y):
    out = box(x + .08, x + .92, y + .08, y + .92, 0, 1.6, faces("#d6d0c4", .25, .15))
    cx, cy, z = x + .5, y + .5, 1.6
    for k in range(5):
        s = .28 - k * .035
        out += box(cx - s, cx + s, cy - s, cy + s, z, z + 4.6, faces("#c8412b", .25, .15))
        out += multi([fq(cx - s, cx + s, cy + s, .35, .65, z + 1, z + 3.4)], "#5b2a1f")
        out += hip_roof(cx - s, cx + s, cy - s, cy + s, z + 4.6, 2.2, "#3f444f", o=.17)
        z += 6.8
    out += line(Q(cx, cy, z - .2), Q(cx, cy, z + 11), "#b08d3c", 1.4)
    out += "".join(f'<ellipse cx="{Q(cx, cy, z + zz)[0]:.1f}" cy="{Q(cx, cy, z + zz)[1]:.1f}" rx="1.6" ry=".7" fill="#d4af37"/>' for zz in (3, 5, 7))
    return out


def torii(x, y):
    out = ""
    for u in (.24, .76):
        out += box(x + u - .04, x + u + .04, y + .93, y + 1.0, 0, 10, faces("#d6452f", .2, .15))
    out += box(x + .14, x + .86, y + .935, y + .995, 7.6, 8.3, faces("#d6452f", .2, .15))
    return out + box(x + .06, x + .94, y + .925, y + 1.005, 10, 11.2, faces("#2b2b2e", .3, .1))


def poles(n):
    """Utility poles along both sides of the avenue, with sagging wires."""
    X, _ = extent(n)
    out = []
    for y in (3.95, 4 + AW + .05):
        xs = [.6 + k * 2.6 for k in range(int((X - .6) / 2.6) + 1)]
        s = ""
        for a, b in zip(xs, xs[1:]):
            for dz in (13, 11.5):
                p, q = Q(a, y, dz), Q(b, y, dz)
                s += f'<path d="M{p[0]:.1f} {p[1]:.1f}Q{(p[0] + q[0]) / 2:.1f} {(p[1] + q[1]) / 2 + 3:.1f} {q[0]:.1f} {q[1]:.1f}" stroke="#3f3f46" stroke-width=".5" fill="none" opacity=".7"/>'
        for a in xs:
            p = Q(a, y)
            s += (f'<path d="M{p[0]:.1f} {p[1]:.1f}v-15M{p[0] - 2.5:.1f} {p[1] - 13:.1f}h5" stroke="#57534e" stroke-width="1.1"/>'
                  f'<rect x="{p[0] - 1.4:.1f}" y="{p[1] - 10.5:.1f}" width="2.8" height="2.4" fill="#9ca3af"/>')
        out.append(s)
    return out


# night: window glass, storefronts, shoji screens and vending-machine panels light up; signboards stay bright
PANES = {**window_panes(("#a9cdea", "#8fb6d8", "#7ea6cc"), shops=("#6b5a49", "#4f6d8c")),
         "#8a6a4f": "paper", shade("#8a6a4f", -0.15): "paper", "#bfe3f5": "cool"}
NEON = [c for s in SIGNS for c in (s, shade(s, -.2))]
BLOSSOM = ("#f6b3c8", "#f9c4d4", "#f29bb6", "#fbd3df")  # stays pink at night


def render(weeks, info, hemisphere="north", seed=55, mode="day"):
    """Narrow lanes, wooden machiya, noren shops, mansion blocks and a pagoda on the busiest day; petals fall."""
    rng = random.Random(seed)
    n = len(weeks)
    level, cmax = scale(weeks)
    best = max(lots(weeks), key=lambda l: l[2])
    grd = [ground(n, "#dcdbe0", ("#aeadb6", "#97969f"), "#a3a5ad", "#f8fafc", dashes=False)]
    X, Y = extent(n)
    grd.append(line(Q(-M, 4.06), Q(X + M, 4.06), "#ffffff", .8) + line(Q(-M, 4 + AW - .06), Q(X + M, 4 + AW - .06), "#ffffff", .8))
    rows, between = rows_init()
    pinks = ("#f6b3c8", "#f9c4d4", "#f29bb6", "#fbd3df")
    for i, d, c, x, y in lots(weeks):
        lv, t = level(c), (c / cmax) ** .5
        delay = .25 + i * .03 + d * .02
        if (i, d) == best[:2] and c:
            grd.append(tile(x, y, "#e7e0d0"))
            rows[d].append((x, rise(tag(pagoda(x, y) + torii(x, y), "landmark", name="pagoda"), x + .5, y + .5, delay, 1.2)))
            continue
        if lv == 0:
            grd.append(tile(x, y, rng.choice(("#cfe2b4", "#c6dcab", "#e9e2d2"))))
            props = ""
            if rng.random() < .25:
                lx, ly = Q(x + .3, y + .7, .5)
                props += (f'<rect x="{lx - 1.6:.1f}" y="{ly - 6:.1f}" width="3.2" height="6" fill="#b8b4ab"/>'
                          f'<path d="M{lx - 3:.1f} {ly - 6:.1f}L{lx:.1f} {ly - 8.5:.1f}L{lx + 3:.1f} {ly - 6:.1f}Z" fill="#9c978d"/>')
            props += park(x, y, rng, pinks, ("blossom",), density=1.5) if rng.random() < .8 else park(x, y, rng, GREENS, ("round", "pine"))
            rows[d].append((x, props))
            continue
        grd.append(tile(x, y, "#ece8e1"))
        x0, x1, y0, y1 = x + .1, x + .9, y + .1, y + .9
        b = (machiya(x + .12, x + .88, y + .16, y + .84, rng) if lv == 1 else tokyo_shop(x0, x1, y0, y1, rng) if lv == 2 else
             apartment(x0, x1, y0, y1, 16 + 10 * t, rng) if lv == 3 else zakkyo(x + .14, x + .86, y + .1, y + .9, 28 + 26 * t, rng))
        rows[d].append((x, rise(b, x + .5, y + .5, delay)))
    avenue, side = road_traffic(n, rng, speed=24, per_lane=5, cross=4, palette=["#f8fafc", "#f8fafc", "#facc15", "#1f2937", "#e5e7eb", "#60a5fa"])
    far, near = poles(n)
    between[3] = [far, f'<g clip-path="url(#board)">{avenue}</g>', near]
    petals = ""
    for _ in range(26):
        x0, y0, dur = rng.uniform(80, 900), rng.uniform(-10, 300), rng.uniform(9, 15)
        petals += (f'<ellipse cx="0" cy="0" rx="1.7" ry="1" fill="{rng.choice(pinks)}" transform="translate({x0:.0f} {y0:.0f})">'
                   f'<animateMotion path="M0 0C-20 40 10 80 -30 120S-60 200 -90 260" dur="{dur:.1f}s" begin="-{rng.uniform(0, dur):.1f}s" '
                   'rotate="auto" repeatCount="indefinite"/></ellipse>')
    body = (clouds(rng, 3, (30, 140)) + paint("".join(grd) + f'<g clip-path="url(#board)">{side}</g>', rows, between) +
            tag(f'<g opacity=".85">{petals}</g>', "petals") + overlay(info, "#d6456b"))
    return card(body, ("#fde8ef", "#fdf9f4"), board_clip(n), look=look(mode, panes=PANES, neon=NEON, soft=BLOSSOM))
