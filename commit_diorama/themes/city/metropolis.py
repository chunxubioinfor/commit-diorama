"""Metropolis: zoned city blocks; parks, houses, shops, mid-rises and towers by activity, with traffic."""
import random

from ...engine import card, clouds, faces, overlay, shade
from ...night import look, window_panes
from .common import (
    ac_unit, board_clip, box, BRICK, fq, GLASS, glaze, GREENS, ground, house, lamps, line, lots,
    multi, paint, park, poly, Q, rise, road_traffic, ROOFS, rows_init, rq, scale, SHOPWALLS, SIGNS,
    tile, top_quad, tower, tree, WALLS, water_tank, windows)


ZONES = ("park", "house", "shop", "midrise", "tower")


def zone(level):
    return ZONES[level]


def shop(x0, x1, y0, y1, wall, awning, h, sign=None):
    out = box(x0, x1, y0, y1, 0, h, faces(wall, .3, .14))
    out += glaze([fq(x0, x1, y1, .07, .93, .6, 4.3)], [rq(x1, y0, y1, .08, .92, .6, 4.3)], "#56789a")
    out += multi([fq(x0, x1, y1, .16, .28, .6, 4.3), rq(x1, y0, y1, .2, .3, .6, 4.3)], "#ffffff", ' opacity=".22"')
    f, r = windows(x0, x1, y0, y1, 6.4, h - 1.2, 3, 2, floor=3.8, win=2.0)
    out += glaze(f, r, "#a9cdea", shade(wall, .5))
    out += poly(top_quad(x0 + .07, x1 - .07, y0 + .07, y1 - .07, h), shade(wall, -.12))
    fs, rs = [[], []], [[], []]
    for k in range(6):
        a, b = x0 + (x1 - x0) * k / 6, x0 + (x1 - x0) * (k + 1) / 6
        fs[k % 2].append([Q(a, y1, 5.4), Q(b, y1, 5.4), Q(b, y1 + .22, 4.1), Q(a, y1 + .22, 4.1)])
        fs[k % 2].append([Q(a, y1 + .22, 4.1), Q(b, y1 + .22, 4.1), Q(b, y1 + .22, 3.3), Q(a, y1 + .22, 3.3)])
    for k in range(4):
        a, b = y0 + (y1 - y0) * k / 4, y0 + (y1 - y0) * (k + 1) / 4
        rs[k % 2].append([Q(x1, a, 5.4), Q(x1, b, 5.4), Q(x1 + .22, b, 4.1), Q(x1 + .22, a, 4.1)])
        rs[k % 2].append([Q(x1 + .22, a, 4.1), Q(x1 + .22, b, 4.1), Q(x1 + .22, b, 3.3), Q(x1 + .22, a, 3.3)])
    out += multi(fs[0], awning) + multi(fs[1], "#ffffff") + multi(rs[0], shade(awning, -.15)) + multi(rs[1], "#e5e7eb")
    if sign:
        ym, xa, xb = (y0 + y1) / 2, x0 + .16, x1 - .16
        out += line(Q(xa + .1, ym, h), Q(xa + .1, ym, h + 1.6), "#6b7280") + line(Q(xb - .1, ym, h), Q(xb - .1, ym, h + 1.6), "#6b7280")
        out += box(xa, xb, ym - .03, ym + .03, h + 1.6, h + 5.4, (shade(sign, .3), sign, shade(sign, -.2)))
        out += multi([fq(xa, xb, ym + .03, .15, .6, h + 3.9, h + 4.6), fq(xa, xb, ym + .03, .15, .85, h + 2.4, h + 3.0)], "#ffffff", ' opacity=".9"')
    return out


def midrise(x0, x1, y0, y1, wall, h, rng):
    out = box(x0, x1, y0, y1, 0, h, faces(wall, .3, .15))
    out += glaze([fq(x0, x1, y1, .06, .94, .6, 3.6)], [rq(x1, y0, y1, .06, .94, .6, 3.6)], "#4f6d8c")
    f, r = windows(x0, x1, y0, y1, 5.2, h - 1.4, 3, 2, floor=3.6, win=2.1)
    out += glaze(f, r, "#9fc4e6", shade(wall, .45))
    out += box(x0 - .03, x1 + .03, y0 - .03, y1 + .03, h, h + .8, faces(shade(wall, .25), .25, .15))
    out += poly(top_quad(x0 + .05, x1 - .05, y0 + .05, y1 - .05, h + .8), shade(wall, -.12))
    if rng.random() < .65:
        out += water_tank(x0 + .3 * (x1 - x0), y0 + .35 * (y1 - y0), h + .8)
    if rng.random() < .7:
        out += ac_unit(x1 - .22, y1 - .2, h + .8)
    return out
# window glass for the night look: glazed panes, tower floor bands, and storefronts that stay open
PANES = {**window_panes(("#a9cdea", "#9fc4e6", "#9cc8e8"), shops=("#56789a", "#4f6d8c")),
         **{shade(g, .4): "front" for g in GLASS}, **{shade(g, .2): "right" for g in GLASS},
         **{c: "crown" for g in GLASS for c in faces(shade(g, .65), .2, .15)}}  # the lit ring under each tower roof
NEON = [c for s in SIGNS for c in (shade(s, .3), s, shade(s, -.2))]  # rooftop shop signs
AWNINGS = ["#e35d5b", "#2f9e72", "#3b7dd8", "#f0a43a", "#8e6bd6", "#ec4899"]


def zoned(kind, x, y, t, rng):
    """Zoned building for a lot; t in [0, 1] sets the height within the zone."""
    if kind == "house":
        out = house(x + .14, x + .86, y + .2, y + .8, rng.choice(WALLS), rng.choice(ROOFS), 6.5 + 2 * t, 5.2,
                    rng.random() < .5, rng.random() < .45)
        return out + (tree(x + .9, y + .9, .5, .55, rng.choice(GREENS)) if rng.random() < .45 else "")
    if kind == "shop":
        return shop(x + .08, x + .92, y + .1, y + .86, rng.choice(SHOPWALLS), rng.choice(AWNINGS), 9.5 + 4 * t,
                    rng.choice(SIGNS) if rng.random() < .55 else None)
    if kind == "midrise":
        return midrise(x + .1, x + .9, y + .1, y + .9, rng.choice(BRICK), 16 + 12 * t, rng)
    return tower(x + .1, x + .9, y + .1, y + .9, rng.choice(GLASS), 34 + 40 * t, rng, rng.choice(("spire", "helipad", "antenna")))


# ---------- metropolis: zoned city ----------

def render(weeks, info, hemisphere="north", seed=11, mode="day"):
    """Zoning: parks, houses, shops, mid-rises and towers by activity; traffic on the avenue."""
    rng = random.Random(seed)
    n = len(weeks)
    level, cmax = scale(weeks)
    grd = [ground(n, "#d6dbe1", ("#a4adb8", "#8a94a1"), "#5d646e")]
    rows, between = rows_init()
    for i, d, c, x, y in lots(weeks):
        kind = zone(level(c))
        if kind == "park":
            grd.append(tile(x, y, "#9fd17c"))
            rows[d].append((x, park(x, y, rng)))
        else:
            grd.append(tile(x, y, "#e8e5df" if kind != "house" else "#b9df98"))
            rows[d].append((x, rise(zoned(kind, x, y, (c / cmax) ** .5, rng), x + .5, y + .5, .25 + i * .03 + d * .02)))
    avenue, side = road_traffic(n, rng)
    far, near = lamps(n, rng)
    between[3] = [far, f'<g clip-path="url(#board)">{avenue}</g>', near]
    body = (clouds(rng, 4, (30, 150)) + paint("".join(grd) + f'<g clip-path="url(#board)">{side}</g>', rows, between)
            + overlay(info, "#3f6fc4"))
    return card(body, ("#d5eafb", "#f7fbff"), board_clip(n), look=look(mode, panes=PANES, neon=NEON))
