"""Medieval: half-timbered market town with churches and a castle; quiet days are patchwork fields."""
import random

from ...engine import card, clouds, faces, overlay, shade, tag
from ...night import look
from .common import (
    AW, board_clip, box, D, extent, face_pts, gable_roof, ground, hip_roof, landmarks, line,
    loop_birds, lots, M, multi, paint, pointed, poly, Q, rise, round_arch, rows_init, scale, segs,
    slim, streets, tile, top_quad, tower, traffic, tree, U)


# ---------- medieval market town ----------

PLASTER = ["#f6efdf", "#f2e4c8", "#efe6d4", "#f9f2e6", "#eadbbd", "#f4e9d0"]
TILES = ["#b5533a", "#a5452e", "#c2643f", "#596678", "#4d5a6c", "#b5533a"]
TIMBER, MSTONE = "#4b3527", "#d6cbb8"
FIELDS = {"wheat": ("#e6c264", "#c9a144"), "plough": ("#b27c53", "#8c5b3a"), "pasture": ("#9ccb6e", "#86b85c"),
          "hay": ("#dcd082", "#c4b86a"), "orchard": ("#93c46b", "#7fae5a")}


def field_of(i, d):
    """(kind, rows run along x?) for a quiet day; neighbouring days share a field, so the land reads as a patchwork."""
    r = random.Random(f"field-{i // 3}-{d // 3 if d < 4 else 3 + (d - 4) // 2}")
    return r.choices(list(FIELDS), (3, 2, 3, 1.5, 1.5))[0], r.random() < .5


def bale(x, y, z):
    sx, sy = Q(x, y, z)
    return (f'<rect x="{sx - 2.2:.1f}" y="{sy - 3:.1f}" width="4.4" height="3" fill="#d9b24c"/>'
            f'<ellipse cx="{sx:.1f}" cy="{sy - 3:.1f}" rx="2.2" ry=".7" fill="#ead07a"/>'
            f'<ellipse cx="{sx + 2.2:.1f}" cy="{sy - 1.5:.1f}" rx="1" ry="1.5" fill="#c49a3a"/>')


def sheep(x, y, z, flip=False):
    sx, sy = Q(x, y, z)
    f = -1 if flip else 1
    return (f'<ellipse cx="{sx + .6:.1f}" cy="{sy:.1f}" rx="2.6" ry=".9" fill="#1f2937" opacity=".15"/>'
            f'<path d="M{sx - 1.2:.1f} {sy - 1.2:.1f}v1.2M{sx + 1.2:.1f} {sy - 1.2:.1f}v1.2" stroke="#3f3a36" stroke-width=".6"/>'
            f'<ellipse cx="{sx:.1f}" cy="{sy - 2.4:.1f}" rx="2.4" ry="1.6" fill="#f6f3ec"/>'
            f'<ellipse cx="{sx - .4:.1f}" cy="{sy - 2.9:.1f}" rx="1.4" ry=".8" fill="#ffffff"/>'
            f'<circle cx="{sx + 2.2 * f:.1f}" cy="{sy - 2.8:.1f}" r=".9" fill="#3b3430"/>')


def field(x, y, kind, along_x, rng):
    base, dark = FIELDS[kind]
    z = .35
    out = box(x + .02, x + .98, y + .02, y + .98, 0, z, faces(base, .08, .2))
    if kind in ("wheat", "plough", "hay"):
        k = 4 if kind == "hay" else 6
        out += segs([(Q(x + .07, y + (m + .5) / k, z), Q(x + .93, y + (m + .5) / k, z)) if along_x else
                     (Q(x + (m + .5) / k, y + .07, z), Q(x + (m + .5) / k, y + .93, z)) for m in range(k)],
                    dark, .9 if kind == "plough" else .7, ' stroke-linecap="round"')
    if kind == "hay" and rng.random() < .7:
        out += bale(x + .32, y + .4, z) + (bale(x + .68, y + .72, z) if rng.random() < .5 else "")
    elif kind == "pasture":
        out += "".join(sheep(x + rng.uniform(.25, .75), y + rng.uniform(.3, .8), z, rng.random() < .5) for _ in range(rng.choice((0, 0, 1))))
    elif kind == "orchard":
        for px, py in rng.sample(((.28, .3), (.72, .32), (.3, .74), (.7, .74)), rng.choice((2, 3))):
            sx, sy = Q(x + px, y + py, z)
            out += tree(x + px, y + py, z, .5, "#7fb85a")
            out += "".join(f'<circle cx="{sx + dx:.1f}" cy="{sy + dy:.1f}" r=".7" fill="#e0483c"/>' for dx, dy in ((-1.5, -6), (1.2, -7.5), (.2, -5)))
    return out


def smoke(pt, rng):
    sx, sy = pt
    out = ""
    for k in range(2):
        b = rng.uniform(0, 2) + k * 2
        out += (f'<circle cx="{sx:.1f}" cy="{sy - 3:.1f}" r="1.5" fill="#eceff2" opacity=".4">'
                f'<animate attributeName="cy" values="{sy:.1f};{sy - 15:.1f}" dur="4s" begin="{b:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="r" values="1;2.8" dur="4s" begin="{b:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values=".6;0" dur="4s" begin="{b:.1f}s" repeatCount="indefinite"/></circle>')
    return out


def timbered(x0, x1, y0, y1, storeys, rng, z=0.0, roof=None, ridge_x=None, smoky=False, door=True):
    """Half-timbered house: stone footing, plaster panels in dark oak frames, jettied upper floors, steep roof."""
    wall, roof = rng.choice(PLASTER), roof or rng.choice(TILES)
    ridge_x = rng.random() < .5 if ridge_x is None else ridge_x
    fh, out = 5.4, ""
    if z == 0:
        out += box(x0, x1, y0, y1, 0, 1.2, faces(MSTONE, .15, .16))
        z = 1.2
    a, b, c, d = x0, x1, y0, y1
    for k in range(storeys):
        o = .05 * k   # jetty: each upper floor overhangs the lane a little
        a, b, c, d = x0, x1 + o, y0, y1 + o
        out += box(a, b, c, d, z, z + fh, faces(wall, .25, .14))
        F, R = face_pts(a, b, c, d), face_pts(a, b, c, d, False)
        beams = [(F(0, z), F(1, z)), (F(0, z + fh), F(1, z + fh)), (R(0, z), R(1, z)), (R(0, z + fh), R(1, z + fh)),
                 (F(0, z + 1.6), F(1, z + 1.6)), (R(0, z + 1.6), R(1, z + 1.6))]
        beams += [(F(u, z), F(u, z + fh)) for u in (0, .5, 1)] + [(R(u, z), R(u, z + fh)) for u in (.5, 1)]
        beams += [(F(0, z + 1.6), F(.17, z + fh)), (F(1, z + 1.6), F(.83, z + fh)), (R(0, z + 1.6), R(.2, z + fh)), (R(1, z + 1.6), R(.8, z + fh))]
        out += segs(beams, TIMBER, .8, ' stroke-linecap="round"')
        wins = [[F(u0, z + 2), F(u1, z + 2), F(u1, z + 4.2), F(u0, z + 4.2)] for u0, u1 in ((.25, .42), (.58, .75))]
        wins += [[R(u0, z + 2), R(u1, z + 2), R(u1, z + 4.2), R(u0, z + 4.2)] for u0, u1 in ((.26, .42), (.58, .74))]
        if k == 0 and door:
            wins = wins[:1] + wins[2:]
            out += poly(round_arch(F, .58, .76, z - 1.2, z + 4.2), "#6b4430", f' stroke="{TIMBER}" stroke-width=".5"')
        out += multi(wins, "#3e4c58", ' stroke="#f3e9d2" stroke-width=".5"')
        z += fh
    rh = 8.5 + rng.uniform(0, 2)
    out += gable_roof(a, b, c, d, z, rh, roof, wall, ridge_x, False)
    if not ridge_x:   # timber in the front gable
        F = face_pts(a, b, c, d)
        out += segs([(F(.5, z), F(.5, z + rh - 1)), (F(.25, z + rh * .45), F(.75, z + rh * .45))], TIMBER, .7)
    cx, cy = (a + .72 * (b - a), (c + d) / 2) if ridge_x else ((a + b) / 2 + .2, c + .16)
    out += box(cx - .05, cx + .05, cy - .05, cy + .05, z + rh * .5, z + rh + 1.8, faces("#b9ab95", .2, .18))
    if smoky:
        out += smoke(Q(cx, cy, z + rh + 1.8), rng)
    return out


def stall(x, y, rng):
    """Market stall: a wooden counter heaped with produce under a striped awning."""
    out = box(x - .2, x + .2, y - .14, y + .14, 0, 3, faces("#b88a5c", .25, .18))
    out += "".join(f'<circle cx="{Q(x + u, y + .1, 3.2)[0]:.1f}" cy="{Q(x + u, y + .1, 3.2)[1]:.1f}" r="1" fill="{rng.choice(("#e0483c", "#f2a33a", "#7cbf4a", "#f5d04c", "#a855f7"))}"/>'
                   for u in (-.14, -.05, .04, .13))
    col = rng.choice(("#d9483b", "#2f8f6a", "#2f6fbd", "#e8a23a"))
    stripes = [[Q(x - .26 + .52 * t0, y - .2, 6.4), Q(x - .26 + .52 * t1, y - .2, 6.4),
                Q(x - .26 + .52 * t1, y + .22, 4.6), Q(x - .26 + .52 * t0, y + .22, 4.6)] for t0, t1 in ((m / 5, (m + 1) / 5) for m in range(5))]
    return out + segs([(Q(x + .2, y + .14, 3), Q(x + .2, y + .2, 4.8))], "#6b4a2f", .7) + multi(stripes[::2], col) + multi(stripes[1::2], "#fff8ea")


def market(x, y, rng):
    out = poly(top_quad(x + .04, x + .96, y + .04, y + .96, .3), "url(#cobble)")
    out += stall(x + .3, y + .34, rng) + stall(x + .7, y + .7, rng)
    return out + (bale(x + .78, y + .3, .3) if rng.random() < .5 else "")


def guildhall(x0, x1, y0, y1, rng):
    """Stone arcade below, two timbered floors above, slate roof with a clock turret."""
    out = box(x0, x1, y0, y1, 0, 6, faces(MSTONE, .2, .15))
    F, R = face_pts(x0, x1, y0, y1), face_pts(x0, x1, y0, y1, False)
    out += multi([round_arch(F, (k + .18) / 3, (k + .82) / 3, 0, 5) for k in range(3)] +
                 [round_arch(R, (k + .2) / 2, (k + .8) / 2, 0, 5) for k in range(2)], "#5a4a3c")
    out += timbered(x0, x1, y0, y1, 2, rng, z=6, roof="#566376", ridge_x=True, door=False)
    zt, xm, ym = 6 + 2 * 5.4 + 9.5, (x0 + x1) / 2 + .05, (y0 + y1) / 2 + .05
    out += box(xm - .1, xm + .1, ym - .1, ym + .1, zt - 2, zt + 4.5, faces("#efe5cf", .2, .15))
    cx, cy = Q(xm, ym + .1, zt + 2.2)
    out += f'<circle cx="{cx - .4:.1f}" cy="{cy:.1f}" r="1.3" fill="#ffffff" stroke="{TIMBER}" stroke-width=".4"/>'
    apex = Q(xm, ym, zt + 11)
    return out + poly([Q(xm - .12, ym + .12, zt + 4.5), Q(xm + .12, ym + .12, zt + 4.5), apex], "#5e6b7e") + poly([Q(xm + .12, ym - .12, zt + 4.5), Q(xm + .12, ym + .12, zt + 4.5), apex], "#475366")


def church(x, y, rng):
    """Stone church: tall lancet windows, buttresses, slate roof and a bell tower with a spire."""
    stone, slate = "#ddd3c2", "#56657a"
    a, b, c, d = x + .06, x + .7, y + .24, y + .74
    out = box(a, b, c, d, 0, 13, faces(stone, .2, .15))
    F = face_pts(a, b, c, d)
    out += multi([pointed(F, u - .055, u + .055, 3, 10.5) for u in (.2, .4, .6, .8)], "#4b5d74", ' stroke="#f1e9da" stroke-width=".6"')
    out += "".join(box(a + (b - a) * u - .025, a + (b - a) * u + .025, d, d + .07, 0, 9, faces(stone, .2, .2)) for u in (.1, .3, .5, .7, .9))
    out += gable_roof(a, b, c, d, 13, 9, slate, stone, True)
    ta, tb, tc, td, th = x + .62, x + .94, y + .5, y + .86, 30
    out += box(ta, tb, tc, td, 0, th, faces(stone, .2, .15))
    TF, TR = face_pts(ta, tb, tc, td), face_pts(ta, tb, tc, td, False)
    out += segs([(TF(0, z), TF(1, z)) for z in (10, 20)] + [(TR(0, z), TR(1, z)) for z in (10, 20)], "#c4b8a4", .7)
    out += multi([pointed(TF, .3, .7, 22, 28.5), pointed(TR, .3, .7, 22, 28.5), pointed(TF, .4, .6, 12, 17)], "#3f3a3a")
    apex = Q((ta + tb) / 2, (tc + td) / 2, th + 24)
    out += poly([Q(ta, td, th), Q(tb, td, th), apex], "#66758a") + poly([Q(tb, tc, th), Q(tb, td, th), apex], "#4b586b")
    return out + f'<path d="M{apex[0]:.1f} {apex[1]:.1f}v-5M{apex[0] - 1.6:.1f} {apex[1] - 3.4:.1f}h3.2" stroke="#e2b33c" stroke-width="1"/>'


def banner(px, py, color, rng):
    """Pennant on a pole whose top is at the screen point (px, py), waving."""
    a, b = "M0 0Q3 -1.2 7 0L7 3.6Q3 2.4 0 3.6Z", "M0 0Q3 1.2 7 .4L7 4Q3 4.8 0 3.6Z"
    return (f'<path d="M{px:.1f} {py + 8:.1f}V{py:.1f}" stroke="#4b3527" stroke-width=".8"/>'
            f'<path transform="translate({px:.1f} {py:.1f})" d="{a}" fill="{color}">'
            f'<animate attributeName="d" values="{a};{b};{a}" dur="{rng.uniform(1.1, 1.5):.1f}s" repeatCount="indefinite"/></path>')


def castle(x, y, rng):
    """Small castle for the best day: crenellated walls, round corner towers with cone roofs, a keep with banners."""
    stone = "#d3c8b3"
    a, b, c, d, t, wh = x + .04, x + .96, y + .04, y + .96, .1, 13

    def wall(x0, x1, y0, y1, h=wh):
        out = box(x0, x1, y0, y1, 0, h, faces(stone, .2, .16))
        along = x1 - x0 > y1 - y0
        k = 6 if along else 5
        for m in range(k):
            if along:
                ma, mb = x0 + (x1 - x0) * (m + .15) / k, x0 + (x1 - x0) * (m + .6) / k
                out += box(ma, mb, y0, y1, h, h + 1.5, faces(stone, .2, .16))
            else:
                ma, mb = y0 + (y1 - y0) * (m + .15) / k, y0 + (y1 - y0) * (m + .6) / k
                out += box(x0, x1, ma, mb, h, h + 1.5, faces(stone, .2, .16))
        return out

    def tower(cx, cy, flag=None):
        sx, sy = Q(cx, cy)
        top, rx, ry = sy - 22, 3.8, 1.8
        out = (f'<rect x="{sx - rx:.1f}" y="{top:.1f}" width="{2 * rx:.1f}" height="{sy - top:.1f}" fill="{stone}"/>'
               f'<rect x="{sx:.1f}" y="{top:.1f}" width="{rx:.1f}" height="{sy - top:.1f}" fill="{shade(stone, -.16)}"/>'
               f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{rx}" ry="{ry}" fill="{shade(stone, -.08)}"/>'
               f'<ellipse cx="{sx:.1f}" cy="{top:.1f}" rx="{rx + .5}" ry="{ry + .3}" fill="{shade(stone, .15)}"/>'
               f'<path d="M{sx - rx - .7:.1f} {top:.1f}L{sx:.1f} {top - 13:.1f}L{sx + rx + .7:.1f} {top:.1f}Z" fill="#b94e36"/>'
               f'<path d="M{sx:.1f} {top - 13:.1f}L{sx + rx + .7:.1f} {top:.1f}L{sx:.1f} {top + .4:.1f}Z" fill="#963b28"/>')
        return out + (banner(sx, top - 21, flag, rng) if flag else "")

    out = wall(a, b, c, c + t) + wall(a, a + t, c, d) + tower(a, c) + tower(b, c, "#2f5fa3")
    ka, kb, kc, kd = x + .34, x + .66, y + .32, y + .64
    out += wall(ka, kb, kc, kd, 32) + wall(ka, kb, kd - .02, kd, 32)
    out += multi([round_arch(face_pts(ka, kb, kc, kd), .4, .6, 22, 27)], "#3f3a3a")
    kx, ky = Q((ka + kb) / 2, (kc + kd) / 2, 33.5)
    out += banner(kx, ky - 9, "#c0392b", rng)
    out += wall(b - t, b, c, d) + wall(a, b, d - t, d)
    out += poly(round_arch(face_pts(a, b, d - t, d), .4, .6, 0, 8), "#4a3a2e")
    return out + tower(a, d) + tower(b, d, "#c0392b")


def windmill(x, y):
    a, b, c, d = x + .34, x + .66, y + .34, y + .66
    out = box(a, b, c, d, 0, 13, faces("#f1ebdf", .2, .15))
    out += poly(round_arch(face_pts(a, b, c, d), .38, .62, 0, 4), "#6b4430")
    out += hip_roof(a, b, c, d, 13, 5, "#7c4f35", o=.06)
    hx, hy = Q((a + b) / 2, d + .05, 12)
    sail = ('<path d="M0 -1.2V-14" stroke="#6b4a2f" stroke-width=".8"/>'
            '<path d="M.5 -3.4L3.4 -3.6L3.4 -14L.5 -14Z" fill="#f6f1e6" stroke="#8a6a4a" stroke-width=".4"/>'
            '<path d="M.5 -6.2H3.4M.5 -9H3.4M.5 -11.8H3.4" stroke="#b49a7c" stroke-width=".3"/>')
    sails = "".join(f'<g transform="rotate({ang})">{sail}</g>' for ang in (0, 90, 180, 270))
    return out + (f'<g transform="matrix(1 {U[1] / U[0]:.3f} 0 1 {hx:.1f} {hy:.1f})"><g>'
                  f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="9s" repeatCount="indefinite"/>{sails}</g>'
                  '<circle r="1.3" fill="#5b3d28"/></g>')


def cart(rng, along_x=True, facing=1):
    """Horse or ox pulling a wooden cart, sometimes loaded with hay; it faces its direction of travel."""
    animal = rng.choice(("#8a5a3a", "#6e4630", "#a47148", "#e2d8c8"))

    def bx(c0, c1, w, z0, z1, colors):
        lo, hi = sorted((c0 * facing, c1 * facing))
        return box(lo, hi, -w, w, z0, z1, colors, q=D) if along_x else box(-w, w, lo, hi, z0, z1, colors, q=D)

    def at(t, s, z):
        return D(t * facing, s, z) if along_x else D(s, t * facing, z)

    out = '<ellipse cx="0" cy="1" rx="6.5" ry="2" fill="#3b2f25" opacity=".15"/>'
    out += bx(-.32, -.04, .1, 1.4, 2.8, faces("#a2703f", .25, .18))
    if rng.random() < .55:
        out += bx(-.31, -.05, .09, 2.8, 4.8, faces("#e6c868", .2, .15))
    wx_, wy_ = at(-.18, .11, 1.3)
    out += f'<circle cx="{wx_:.1f}" cy="{wy_:.1f}" r="1.7" fill="#5a3e28" stroke="#3b2a1c" stroke-width=".5"/>'
    out += line(at(-.04, 0, 2.2), at(.08, 0, 2.8), "#6b4a2f", .7)
    out += segs([(at(t, .05, 0), at(t, .05, 2.2)) for t in (.1, .26)], "#3b2a1c", .7)
    out += bx(.06, .3, .055, 2.2, 3.8, faces(animal, .25, .18))
    return out + bx(.28, .37, .045, 3.2, 4.8, faces(animal, .25, .18))


def churches(day_lots, level):
    """One church per 4-week block at most: its busiest level-4 day."""
    best = {}
    for i, d, c, _, _ in day_lots:
        if level(c) == 4 and c > best.get(i // 4, (0, None))[0]:
            best[i // 4] = (c, (i, d))
    return {key for _, key in best.values()}


def windmill_lots(day_lots, n):
    """Two quiet lots, about a third and two thirds into the year, for the windmills."""
    quiet = [(i, d) for i, d, c, _, _ in day_lots if not c and d in (1, 2, 5)]
    picks = []
    for target in (n * .3, n * .68):
        if quiet:
            picks.append(min(quiet, key=lambda k: (abs(k[0] - target), k[1])))
    return set(picks)


# night: candlelit windows, firelit doorways, market arcades and gates; the church's tall windows and the
# castle's openings glow (they only stand on the busiest days)
PANES = {"#3e4c58": "front", "#6b4430": "shop", "#5a4a3c": "shop", "#4a3a2e": "shop", "#3f3a3a": "shop", "#4b5d74": "paper"}
CANDLE = ("#ffb257", "#ff9d45", "#ffc978")


def render(weeks, info, hemisphere="north", seed=33, mode="day"):
    """A storybook market town: half-timbered houses, market stalls, guild halls and churches by activity,
    a castle on the best day, patchwork fields, windmills and carts on cobbled lanes."""
    rng = random.Random(seed)
    n = len(weeks)
    level, cmax = scale(weeks)
    day_lots = lots(weeks)
    best, _ = landmarks(day_lots)
    chapels, mills = churches(day_lots, level), windmill_lots(day_lots, n)
    grd = [ground(n, "#a9cf74", ("#b98a5e", "#9a6d45"), "url(#cobble)", dashes=False, crossings=False)]
    rows, between = rows_init()
    for i, d, c, x, y in day_lots:
        lv, delay = level(c), .3 + i * .03 + d * .02
        if not c:
            kind, along = field_of(i, d)
            body = field(x, y, "pasture" if (i, d) in mills else kind, along, rng)
            if (i, d) in mills:
                body += tag(windmill(x, y), "windmill", x=Q(x + .5, y + .5)[0], y=Q(x + .5, y + .5)[1])
            rows[d].append((x, body))
            continue
        grd.append(tile(x, y, "#cdb98f", .3))
        if (i, d) == best:
            b = tag(castle(x, y, rng), "landmark", name="castle")
        elif (i, d) in chapels:
            b = church(x, y, rng)
        elif lv >= 3 and rng.random() < (.3 if lv == 3 else .4):
            b = guildhall(x + .1, x + .9, y + .16, y + .84, rng)
        elif lv == 2 and rng.random() < .25:
            rows[d].append((x, market(x, y, rng)))
            continue
        else:
            storeys = {1: 1, 2: 2, 3: 3, 4: 3}[lv]
            x0, x1 = x + rng.uniform(.12, .2), x + 1 - rng.uniform(.16, .24)
            b = timbered(x0, x1, y + .2, y + .78, storeys, rng, smoky=rng.random() < .3)
            if lv == 1 and rng.random() < .5:
                b += tree(x + .86, y + .86, .3, .55, rng.choice(("#6dbb5a", "#7fc763", "#5aa64f")))
        rows[d].append((x, rise(b, x + .5, y + .5, delay, .9)))
    X, Y = extent(n)
    carts = (traffic((-M - .5, 4.2), (X + M + .5, 4.2), 3, 7, rng, lambda r: cart(r, True, 1)) +
             traffic((X + M + .5, 4 + AW - .2), (-M - .5, 4 + AW - .2), 3, 7, rng, lambda r: cart(r, True, -1)))
    between[3] = [f'<g clip-path="url(#board)">{carts}</g>']
    side = ""
    for a, b in rng.sample(streets(n), min(4, len(streets(n)))):
        lane, down = (a + b) / 2, rng.random() < .5
        ends = [(lane, -M - .5), (lane, Y + M + .5)]
        side += traffic(ends[0] if down else ends[1], ends[1] if down else ends[0], 1, 6, rng,
                        lambda r, f=(1 if down else -1): cart(r, False, f))
    defs = board_clip(n) + ('<pattern id="cobble" width="5" height="4" patternUnits="userSpaceOnUse"><rect width="5" height="4" fill="#bba788"/>'
                            '<rect x=".4" y=".4" width="2" height="1.4" rx=".6" fill="#d2c1a3"/><rect x="2.9" y="2.3" width="1.8" height="1.3" rx=".6" fill="#cbb999"/>'
                            '<rect x="2.8" y=".3" width="1.6" height="1.2" rx=".5" fill="#a89373"/><rect x=".2" y="2.2" width="1.8" height="1.3" rx=".5" fill="#c4b192"/></pattern>')
    body = (clouds(rng, 4, (30, 140)) + paint("".join(grd) + f'<g clip-path="url(#board)">{side}</g>', rows, between)
            + loop_birds(rng, 2, (160, 460), (40, 100), "#5b4636") + overlay(info, "#a4532f"))
    return slim(card(body, ("#cfe6f5", "#fff5e1"), defs, look=look(mode, panes=PANES, warm=CANDLE, share=(.5, .35))))
