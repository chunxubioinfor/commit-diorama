"""Construction: a city that keeps growing; the latest weeks are building sites with cranes."""
import math
import random

from ...engine import card, clouds, faces, fit, overlay, shade, tag
from ...night import look, window_panes
from .common import (
    ac_unit, board_clip, box, BRICK, CAR_COLORS, fq, GLASS, glaze, ground, house, lamps, line, lots,
    multi, paint, park, poly, Q, rise, road_traffic, ROOFS, rows_init, rq, scale, SHOPWALLS, tile,
    top_quad, WALLS, water_tank, windows)


def pop(content, delay):
    """Make content appear at `delay` seconds, once (one floor of a building going up)."""
    t = delay + 0.12
    return (f'<g><animate attributeName="opacity" values="0;0;1" keyTimes="0;{delay / t:.4f};1" dur="{t:.2f}s" '
            f'fill="freeze"/>{content}</g>')


# ---------- under construction ----------

def floors_building(x0, x1, y0, y1, nfl, fh, wall, glass, delay, step=.11, bands=False, cap="cornice", rng=None, per=1):
    """A building that goes up `per` floors at a time."""
    out, chunk = "", ""
    for k in range(nfl):
        za, zb = k * fh, (k + 1) * fh
        s = box(x0, x1, y0, y1, za, zb, faces(wall, .4 if bands else .3, .16))
        if k == 0:
            s += glaze([fq(x0, x1, y1, .06, .94, .5, fh - .9)], [rq(x1, y0, y1, .06, .94, .5, fh - .9)], "#4f6d8c")
        elif bands:
            s += multi([fq(x0, x1, y1, 0, 1, za + .9, zb - .9)], shade(glass, .35), ' opacity=".6"')
            s += multi([rq(x1, y0, y1, 0, 1, za + .9, zb - .9)], shade(glass, .15), ' opacity=".5"')
        else:
            f, r = windows(x0, x1, y0, y1, za + fh * .28, za + fh * .28 + fh * .5, 3, 2, floor=fh, win=fh * .5)
            s += glaze(f, r, glass, shade(wall, .45))
        chunk += s
        if k % per == per - 1 or k == nfl - 1:
            out += pop(chunk, delay + (k - k % per) * step)
            chunk = ""
    z = nfl * fh
    top = box(x0 - .03, x1 + .03, y0 - .03, y1 + .03, z, z + .8, faces(shade(wall, .25), .25, .15))
    top += poly(top_quad(x0 + .05, x1 - .05, y0 + .05, y1 - .05, z + .8), shade(wall, -.12))
    if cap == "tank":
        top += water_tank(x0 + .3 * (x1 - x0), y0 + .35 * (y1 - y0), z + .8)
    elif cap == "spire":
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        top += line(Q(cx, cy, z + .8), Q(cx, cy, z + 14), "#64748b", 1.2)
    if rng and rng.random() < .6:
        top += ac_unit(x1 - .22, y1 - .2, z + .8)
    return out + pop(top, delay + nfl * step)


def construction_site(x0, x1, y0, y1, built, fh, rng):
    """Concrete frame with scaffolding and safety netting; finished walls on the lowest floors."""
    out = ""
    for k in range(built):
        za = k * fh
        if k < built - 2:
            out += box(x0, x1, y0, y1, za, za + fh, faces("#e4ddd2", .3, .16))
            f, r = windows(x0, x1, y0, y1, za + 1.1, za + 3.1, 3, 2, floor=fh, win=2)
            out += glaze(f, r, "#9fc4e6")
            continue
        out += box(x0, x1, y0, y1, za, za + .7, faces("#c9ccd1", .25, .2))
        out += poly(top_quad(x0 + .05, x1 - .05, y0 + .05, y1 - .05, za + .7), "#8f949b", ' opacity=".35"')
        for cx, cy in ((x1 - .05, y0 + .05), (x0 + .05, y1 - .05), (x1 - .05, y1 - .05)):
            out += box(cx - .04, cx + .04, cy - .04, cy + .04, za + .7, za + fh, faces("#b4b9c0", .25, .2))
    zt = built * fh
    out += box(x0, x1, y0, y1, zt, zt + .7, faces("#c9ccd1", .25, .2))
    ys, xs = y1 + .07, x1 + .07
    grid = "".join(line(Q(x0 + (x1 - x0) * u, ys, 0), Q(x0 + (x1 - x0) * u, ys, zt + 3), "#9aa1aa", .6) for u in (0, .33, .67, 1))
    grid += "".join(line(Q(xs, y0 + (y1 - y0) * u, 0), Q(xs, y0 + (y1 - y0) * u, zt + 3), "#8a919a", .6) for u in (0, .5, 1))
    grid += "".join(line(Q(x0, ys, z), Q(x1, ys, z), "#9aa1aa", .6) + line(Q(xs, y0, z), Q(xs, y1, z), "#8a919a", .6)
                    for z in [fh * m for m in range(1, built + 1)])
    net_z = max(0, zt - 2 * fh)
    out += multi([rq(xs, y0, y1, 0, 1, net_z, zt - fh * .4)], "#34d399", ' opacity=".2"') + grid
    out += "".join(line(Q(cx, cy, zt + .7), Q(cx, cy, zt + 2.6), "#7c6f64", .6)
                   for cx, cy in ((x0 + .1, y1 - .05), (x1 - .05, y1 - .05), (x1 - .05, y0 + .1), (x0 + .4, y1 - .05)))
    return out


def cone(x, y):
    sx, sy = Q(x, y, .5)
    return (f'<path d="M{sx - 1.6:.1f} {sy:.1f}L{sx:.1f} {sy - 4.5:.1f}L{sx + 1.6:.1f} {sy:.1f}Z" fill="#f97316"/>'
            f'<path d="M{sx - .9:.1f} {sy - 2:.1f}h1.8" stroke="#fff" stroke-width=".8"/>')


def materials(x, y, rng):
    out = box(x - .2, x + .2, y - .08, y + .08, .5, 1.6, faces("#c08552", .25, .2))
    out += box(x - .17, x + .17, y - .06, y + .06, 1.6, 2.6, faces("#c08552", .25, .2))
    return out + cone(x + .3, y + .2) + cone(x - .32, y + .25)


def crane(x, y, mast, rng, dur=12.0):
    """Tower crane whose jib slowly swings back and forth, lifting a load."""
    out = box(x - .09, x + .09, y - .09, y + .09, 0, mast, faces("#f4c430", .3, .2))
    zig = "M" + "L".join("%.1f %.1f" % Q(x + (-.09 if k % 2 else .09), y + .09, k * 4) for k in range(int(mast / 4) + 1))
    out += f'<path d="{zig}" stroke="#b7860b" stroke-width=".6" fill="none"/>'
    out += box(x - .17, x + .17, y - .17, y + .17, mast, mast + 3.6, faces("#f4c430", .3, .2))
    out += poly(fq(x - .17, x + .17, y + .17, .2, .8, mast + 1.2, mast + 3), "#bfe3f5")
    out += line(Q(x, y, mast + 3.6), Q(x, y, mast + 11), "#e0a800", 1.4)
    zj, L = mast + 2.6, 3.0
    th0, amp = rng.uniform(-.5, .3), .8
    ths = [th0 + amp * math.sin(2 * math.pi * k / 12) for k in range(13)]

    def pts(r, z=zj):
        return [Q(x + r * math.cos(t), y + r * math.sin(t), z) for t in ths]

    tips, backs, trol, loads = pts(L), pts(-.42 * L), pts(.68 * L), pts(.68 * L, zj - 18)
    an = f'dur="{dur}s" repeatCount="indefinite"'

    def vals(ps, k):
        return ";".join(f"{p[k]:.1f}" for p in ps)

    mx, my = Q(x, y, zj)
    out += (f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{backs[0][0]:.1f}" y2="{backs[0][1]:.1f}" stroke="#d9a514" stroke-width="2.6">'
            f'<animate attributeName="x2" values="{vals(backs, 0)}" {an}/><animate attributeName="y2" values="{vals(backs, 1)}" {an}/></line>')
    out += (f'<rect x="{backs[0][0] - 2.5:.1f}" y="{backs[0][1] - 1.5:.1f}" width="5" height="4" fill="#6b7280">'
            f'<animate attributeName="x" values="{";".join(f"{p[0] - 2.5:.1f}" for p in backs)}" {an}/>'
            f'<animate attributeName="y" values="{";".join(f"{p[1] - 1.5:.1f}" for p in backs)}" {an}/></rect>')
    out += (f'<line x1="{trol[0][0]:.1f}" y1="{trol[0][1]:.1f}" x2="{loads[0][0]:.1f}" y2="{loads[0][1]:.1f}" stroke="#374151" stroke-width=".6">'
            f'<animate attributeName="x1" values="{vals(trol, 0)}" {an}/><animate attributeName="y1" values="{vals(trol, 1)}" {an}/>'
            f'<animate attributeName="x2" values="{vals(loads, 0)}" {an}/><animate attributeName="y2" values="{vals(loads, 1)}" {an}/></line>')
    out += (f'<rect x="{loads[0][0] - 4:.1f}" y="{loads[0][1]:.1f}" width="8" height="2.2" fill="#ea580c">'
            f'<animate attributeName="x" values="{";".join(f"{p[0] - 4:.1f}" for p in loads)}" {an}/>'
            f'<animate attributeName="y" values="{vals(loads, 1)}" {an}/></rect>')
    out += (f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{tips[0][0]:.1f}" y2="{tips[0][1]:.1f}" stroke="#f4c430" stroke-width="2.2">'
            f'<animate attributeName="x2" values="{vals(tips, 0)}" {an}/><animate attributeName="y2" values="{vals(tips, 1)}" {an}/></line>')
    return tag(out, "crane", x=Q(x, y)[0], y=Q(x, y)[1])


# night: finished floors and shopfronts are lit, crane cabins glow, sites get floodlights and crane beacons
PANES = {**window_panes(("#9fc4e6",), shops=("#4f6d8c",)), shade("#9fc4e6", .35): "front", shade("#9fc4e6", .15): "right",
         "#bfe3f5": "cool"}


@fit
def render(weeks, info, hemisphere="north", seed=44, recent=6, detail=0, mode="day"):
    """Finished city goes up floor by floor; the last weeks are still being built, with cranes."""
    rng = random.Random(seed)
    n = len(weeks)
    level, cmax = scale(weeks)
    grd = [ground(n, "#d6dbe1", ("#a4adb8", "#8a94a1"), "#5d646e")]
    rows, between = rows_init()
    sites = []
    for i, d, c, x, y in lots(weeks):
        lv, t = level(c), (c / cmax) ** .5
        new = i >= n - recent
        if lv == 0:
            if new:
                grd.append(tile(x, y, "#d9bc8f"))
                rows[d].append((x, materials(x + .5, y + .5, rng) if rng.random() < .5 else cone(x + .3, y + .7) + cone(x + .7, y + .4)))
            else:
                grd.append(tile(x, y, "#9fd17c"))
                rows[d].append((x, park(x, y, rng)))
            continue
        x0, x1, y0, y1 = x + .1, x + .9, y + .1, y + .9
        nfl, fh = {1: (2, 4.2), 2: (3, 4.0), 3: (5 + round(3 * t), 3.8), 4: (9 + round(8 * t), 3.6)}[lv]
        if new:
            grd.append(tile(x, y, "#d9bc8f"))
            built = max(1, round(nfl * rng.uniform(.35, .7)))
            rows[d].append((x, rise(construction_site(x0, x1, y0, y1, built, fh, rng), x + .5, y + .5, .4 + (i - n + recent) * .1)))
            sites.append((nfl * fh, i, d, x, y))
            continue
        grd.append(tile(x, y, "#e8e5df"))
        delay = .2 + i * .045 + d * .02
        if lv == 1:
            b = rise(house(x + .14, x + .86, y + .2, y + .8, rng.choice(WALLS), rng.choice(ROOFS), 7, 5.2, rng.random() < .5, rng.random() < .4),
                     x + .5, y + .5, delay)
        else:
            b = floors_building(x0, x1, y0, y1, nfl, fh, rng.choice(GLASS if lv == 4 else BRICK + SHOPWALLS), "#9fc4e6", delay,
                                bands=lv == 4, cap=rng.choice(("tank", "spire", "plain")) if lv >= 3 else "plain", rng=rng, per=1 + detail)
        rows[d].append((x, b))
    picked = []
    for h, i, d, x, y in sorted(sites, reverse=True):
        if all(abs(i - pi) >= 2 for pi, *_ in picked) and len(picked) < 3:
            picked.append((i, d, x, y, h))
    for i, d, x, y, h in picked:
        rows[d].append((x + .01, crane(x + .5, y + .5, min(h + 30, 110), rng)))
    avenue, side = road_traffic(n, rng, trucks=.3, palette=CAR_COLORS + ["#f59e0b", "#f59e0b"])
    far, near = lamps(n, rng)
    between[3] = [far, f'<g clip-path="url(#board)">{avenue}</g>', near]
    body = clouds(rng, 4, (30, 150)) + paint("".join(grd) + f'<g clip-path="url(#board)">{side}</g>', rows, between) + overlay(info, "#e08a00")
    return card(body, ("#dcecf8", "#fbfaf6"), board_clip(n), look=look(mode, panes=PANES))
