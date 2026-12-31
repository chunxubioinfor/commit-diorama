"""Venice: palazzi rising from a lagoon; quiet days are open water with gondolas and a vaporetto."""
import math
import random

from ...engine import card, clouds, faces, fit, overlay, shade, tag
from ...night import look
from .common import (
    AW, board_clip, box, D, extent, face_pts, hip_roof, landmarks, line, loop_birds, lots, M, multi,
    paint, pointed, poly, Q, rise, round_arch, rows_init, scale, segs, slim, streets, traffic, wx,
    wy)


# ---------- Venice ----------

STUCCO = ["#e7b46a", "#d98058", "#e6a19b", "#ef9f7c", "#f2dfbd", "#e4c393", "#c86e5a", "#f1d19a", "#d9a3b4"]
ISTRIA, LAGOON, VROOF = "#f4efe4", "#63b2a6", "#c4623f"
PALINE = ["#c0392b", "#2f5fa3", "#1f7a5a", "#d4a017"]
VGLASS = "#34434f"


def _chimney_art(x, y, z):
    out = box(x - .035, x + .035, y - .035, y + .035, z, z + 2.2, faces("#e8dccb", .2, .18))
    sx, sy = Q(x, y, z + 2.2)
    return out + (f'<path d="M{sx - .8:.1f} {sy:.1f}L{sx + .8:.1f} {sy:.1f}L{sx + 1.8:.1f} {sy - 2.4:.1f}L{sx - 1.8:.1f} {sy - 2.4:.1f}Z" fill="#c95f3d"/>'
                  f'<path d="M{sx:.1f} {sy:.1f}L{sx + .8:.1f} {sy:.1f}L{sx + 1.8:.1f} {sy - 2.4:.1f}L{sx:.1f} {sy - 2.4:.1f}Z" fill="#a54a30"/>'
                  f'<ellipse cx="{sx:.1f}" cy="{sy - 2.4:.1f}" rx="1.8" ry=".6" fill="#7d3a26"/>')


def _palina_art(color):
    a, b = Q(0, 0, -.6), Q(0, 0, 8.5)
    return (line(a, b, "#f8f6f0", 1.5) + line(a, b, color, 1.5, ' stroke-dasharray="1.8 1.8"') +
            f'<circle cx="{b[0]:.1f}" cy="{b[1]:.1f}" r="1" fill="{color}"/>')


# every chimney and mooring pole is the same drawing, so it is defined once and placed with <use>
PROPS = (f'<g id="chimney" transform="translate({-Q(0, 0)[0]} {-Q(0, 0)[1]})">{_chimney_art(0, 0, 0)}</g>' +
         "".join(f'<g id="palina{k}" transform="translate({-Q(0, 0)[0]} {-Q(0, 0)[1]})">{_palina_art(c)}</g>'
                 for k, c in enumerate(PALINE)))


def funnel_chimney(x, y, z):
    """Venetian chimney: a thin shaft under a wide inverted cone."""
    sx, sy = Q(x, y, z)
    return f'<use href="#chimney" x="{sx:.1f}" y="{sy:.1f}"/>'


def palina(x, y, color):
    """Striped mooring pole standing in the water."""
    sx, sy = Q(x, y)
    return f'<use href="#palina{PALINE.index(color)}" x="{sx:.1f}" y="{sy:.1f}"/>'


def palazzo(x0, x1, y0, y1, storeys, rng, lite=False):
    """A Venetian palazzo standing in the lagoon: stone plinth, stucco, Gothic windows, water door."""
    wall, fh, base = rng.choice(STUCCO), 5.2, 1.6
    h = base + storeys * fh
    F, R = face_pts(x0, x1, y0, y1), face_pts(x0, x1, y0, y1, False)
    out = "" if lite else (   # reflection
        poly([Q(x0, y1, 0), Q(x1, y1, 0), Q(x1, y1, -h * .45), Q(x0, y1, -h * .45)], wall, ' opacity=".25"') +
        poly([Q(x1, y0, 0), Q(x1, y1, 0), Q(x1, y1, -h * .45), Q(x1, y0, -h * .45)], shade(wall, -.2), ' opacity=".2"'))
    out += box(x0, x1, y0, y1, -1, base, faces(ISTRIA, .1, .16))
    out += box(x0, x1, y0, y1, base, h, faces(wall, .3, .15))
    wide = x1 - x0 > .68
    nf = 3 if wide else 2
    du = (.36, .64) if wide else rng.choice(((.16, .46), (.54, .84)))
    glass, small, rails, extra = [], [], [], ""
    for k in range(storeys):
        z0 = base + k * fh
        if k:
            rails += [(F(0, z0), F(1, z0)), (R(0, z0), R(1, z0))]
            glass += [pointed(R, u0, u1, z0 + 1.1, z0 + 4.2) for u0, u1 in ((.18, .4), (.6, .82))]
        else:
            glass.append([R(.4, z0 + 1.2), R(.6, z0 + 1.2), R(.6, z0 + 3.2), R(.4, z0 + 3.2)])
        if k == 0:
            small += [[F(u0, z0 + 1.4), F(u1, z0 + 1.4), F(u1, z0 + 3.4), F(u0, z0 + 3.4)]
                      for u0, u1 in (((m + .32) / nf, (m + .68) / nf) for m in range(nf)) if u1 <= du[0] or u0 >= du[1]]
        elif k == 1:   # piano nobile: a run of tall ogee windows over a stone balcony
            m = 4 if wide else 3
            lo, hi = (.18, .82) if wide else (.14, .86)
            step = (hi - lo) / m
            glass += [pointed(F, lo + step * (q + .12), lo + step * (q + .88), z0 + 1, z0 + 4.4, True) for q in range(m)]
            extra += box(x0 + (x1 - x0) * (lo - .04), x0 + (x1 - x0) * (hi + .04), y1, y1 + .12, z0 - .2, z0 + .3, faces(ISTRIA, .1, .16))
            bx = [x0 + (x1 - x0) * (lo - .04 + (hi - lo + .08) * t / 8) for t in range(9)]
            extra += segs([(Q(b, y1 + .12, z0 + .3), Q(b, y1 + .12, z0 + 1.7)) for b in bx] +
                          [(Q(bx[0], y1 + .12, z0 + 1.7), Q(bx[-1], y1 + .12, z0 + 1.7))], ISTRIA, .55)
        else:
            glass += [pointed(F, (q + .28) / nf, (q + .72) / nf, z0 + 1.1, z0 + 4.3) for q in range(nf)]
    out += segs(rails, ISTRIA, .7, ' opacity=".85"')
    out += multi(glass, VGLASS, f' stroke="{ISTRIA}" stroke-width=".65" stroke-linejoin="round"')
    out += multi(small, VGLASS, f' stroke="{ISTRIA}" stroke-width=".5"')
    out += poly(pointed(F, du[0], du[1], 0, base + 3.4), "#2c4a3e", f' stroke="{ISTRIA}" stroke-width=".8" stroke-linejoin="round"')
    out += extra
    out += box(x0 - .03, x1 + .03, y0 - .03, y1 + .03, h, h + .8, faces(ISTRIA, .1, .16))   # cornice
    top = h + .8
    if rng.random() < .7:
        out += hip_roof(x0, x1, y0, y1, top, 3.2, VROOF, o=.05)
        out += "".join(funnel_chimney(x0 + (x1 - x0) * u, y0 + .14, top + 1) for u in rng.sample((.22, .5, .78), rng.choice((1, 2))))
    else:   # flat roof with a wooden altana terrace
        a, b, c, d = x0 + .1, x0 + .1 + (x1 - x0) * .5, y0 + .1, y0 + .1 + (y1 - y0) * .5
        zd = top + 2.6
        out += segs([(Q(px, py, top), Q(px, py, zd)) for px, py in ((b, d), (a, d), (b, c))], "#7a5434", .8)
        out += box(a, b, c, d, zd, zd + .5, faces("#b0835a", .2, .2))
        out += segs([(Q(a, d, zd + 2), Q(b, d, zd + 2)), (Q(b, c, zd + 2), Q(b, d, zd + 2))] +
                    [(Q(px, py, zd + .5), Q(px, py, zd + 2)) for px, py in ((a, d), (b, d), (b, c), ((a + b) / 2, d))], "#7a5434", .6)
        out += funnel_chimney(x1 - .16, y1 - .2, top)
    if rng.random() < .55:
        col = rng.choice(PALINE)
        out += "" if lite else "".join(palina(x0 + (x1 - x0) * u, y1 + .2, col) for u in (du[0] - .1, du[1] + .1) if 0 <= u <= 1)
    return out


def campanile(x, y):
    """Brick bell tower with a white belfry and a green pyramid spire, for the busiest day."""
    a, b, c, d = x + .3, x + .7, y + .3, y + .7
    brick, h = "#b85a40", 58
    F, R = face_pts(a, b, c, d), face_pts(a, b, c, d, False)
    out = (poly([Q(a, d, 0), Q(b, d, 0), Q(b, d, -30), Q(a, d, -30)], brick, ' opacity=".2"') +
           box(a - .05, b + .05, c - .05, d + .05, -1, 3, faces(ISTRIA, .1, .16)) + box(a, b, c, d, 3, h, faces(brick, .22, .16)))
    out += segs([(F(u, 3), F(u, h)) for u in (.22, .5, .78)] + [(R(u, 3), R(u, h)) for u in (.22, .5, .78)], shade(brick, .22), .8)
    out += box(a - .03, b + .03, c - .03, d + .03, h, h + 1, faces(ISTRIA, .1, .16))
    out += box(a, b, c, d, h + 1, h + 10, faces(ISTRIA, .1, .16))
    out += multi([round_arch(F, u0, u1, h + 2, h + 8.6) for u0, u1 in ((.1, .3), (.4, .6), (.7, .9))] +
                 [round_arch(R, u0, u1, h + 2, h + 8.6) for u0, u1 in ((.1, .3), (.4, .6), (.7, .9))], "#4b3a33")
    out += box(a - .03, b + .03, c - .03, d + .03, h + 10, h + 11, faces(ISTRIA, .1, .16))
    out += box(a + .02, b - .02, c + .02, d - .02, h + 11, h + 15, faces(brick, .22, .16))
    apex = Q((a + b) / 2, (c + d) / 2, h + 34)
    out += poly([Q(a, d, h + 15), Q(b, d, h + 15), apex], "#64a88d") + poly([Q(b, c, h + 15), Q(b, d, h + 15), apex], "#4b8a72")
    return out + f'<path d="M{apex[0]:.1f} {apex[1]:.1f}v-4" stroke="#e8b931" stroke-width="1.2"/><circle cx="{apex[0]:.1f}" cy="{apex[1] - 4.5:.1f}" r="1.2" fill="#f2c94c"/>'


def basilica(x, y):
    """Domed basilica with five gilded portals, for the second-busiest day."""
    a, b, c, d = x + .05, x + .95, y + .12, y + .9
    marble, h = "#f1e6d3", 15
    F, R = face_pts(a, b, c, d), face_pts(a, b, c, d, False)
    out = poly([Q(a, d, 0), Q(b, d, 0), Q(b, d, -8), Q(a, d, -8)], marble, ' opacity=".25"')
    out += box(a, b, c, d, -1, 1.2, faces(ISTRIA, .1, .16)) + box(a, b, c, d, 1.2, h, faces(marble, .2, .14))
    arches = [((k + .14) / 5, (k + .86) / 5) for k in range(5)]
    out += multi([round_arch(F, u0, u1, 1.2, 8.6) for u0, u1 in arches], "#6b5643")
    out += multi([round_arch(F, u0 + .03, u1 - .03, 9.6, 13.8) for u0, u1 in arches] +
                 [round_arch(R, u0, u1, 6, 12.6) for u0, u1 in ((.15, .45), (.55, .85))], "#e2b33c")
    out += box(a - .02, b + .02, c - .02, d + .02, h, h + .7, faces(ISTRIA, .1, .16))
    for u, r in ((.2, 4.4), (.5, 5.6), (.8, 4.4)):
        sx, sy = Q(a + (b - a) * u, (c + d) / 2, h + .7)
        out += (f'<rect x="{sx - r * .8:.1f}" y="{sy - 2.6:.1f}" width="{r * 1.6:.1f}" height="2.6" fill="{marble}"/>'
                f'<rect x="{sx:.1f}" y="{sy - 2.6:.1f}" width="{r * .8:.1f}" height="2.6" fill="{shade(marble, -.15)}"/>'
                f'<path d="M{sx - r:.1f} {sy - 2.6:.1f}A{r:.1f} {r * 1.15:.1f} 0 0 1 {sx + r:.1f} {sy - 2.6:.1f}Z" fill="url(#dome)"/>'
                f'<rect x="{sx - .8:.1f}" y="{sy - 2.6 - r * 1.15 - 2.2:.1f}" width="1.6" height="2.4" fill="#e9dcc6"/>'
                f'<path d="M{sx:.1f} {sy - 2.6 - r * 1.15 - 2.2:.1f}v-3M{sx - 1:.1f} {sy - 2.6 - r * 1.15 - 4.2:.1f}h2" stroke="#e8b931" stroke-width=".8"/>')
    return out


def rialto(x, y0, y1):
    """Covered stone bridge humping over the Grand Canal, which runs along x between y0 and y1."""
    xa, xb, span = x + .04, x + .96, y1 - y0
    ys = [y0 + span * k / 12 for k in range(13)]

    def deck(y):
        return 2.4 + 4.4 * math.sin(math.pi * (y - y0) / span)

    def arch(y):
        return -.6 + 4.2 * math.sin(math.pi * (y - y0) / span)

    out = poly([Q(xa, yy, deck(yy)) for yy in ys] + [Q(xb, yy, deck(yy)) for yy in reversed(ys)], "#e6dac5")
    out += poly([Q(xb, yy, deck(yy)) for yy in ys] + [Q(xb, y1, -1)] + [Q(xb, yy, arch(yy)) for yy in reversed(ys[1:-1])] + [Q(xb, y0, -1)], ISTRIA)
    out += f'<path d="M{"L".join("%.1f %.1f" % Q(xb, yy, arch(yy)) for yy in ys[1:-1])}" fill="none" stroke="#b9ad97" stroke-width="1.2"/>'
    ym = (y0 + y1) / 2
    for side in (ys[:6], ys[7:]):   # arcades of shops on both ramps
        out += poly([Q(xb - .1, yy, deck(yy)) for yy in side] + [Q(xb - .1, yy, deck(yy) + 3.6) for yy in reversed(side)], "#efe6d6")
        out += multi([[Q(xb - .1, yy - span * .025, deck(yy) + .4), Q(xb - .1, yy + span * .025, deck(yy) + .4),
                       Q(xb - .1, yy + span * .025, deck(yy) + 2.6), Q(xb - .1, yy - span * .025, deck(yy) + 2.6)] for yy in side[1:-1]], "#5a4a3c")
        out += poly([Q(xa + .1, yy, deck(yy) + 3.6) for yy in side] + [Q((xa + xb) / 2, yy, deck(yy) + 5.4) for yy in reversed(side)], "#d4744f")
        out += poly([Q((xa + xb) / 2, yy, deck(yy) + 5.4) for yy in side] + [Q(xb - .08, yy, deck(yy) + 3.6) for yy in reversed(side)], "#b65a3a")
    zt = deck(ym)
    out += box(xa + .08, xb - .08, ym - .16, ym + .16, zt, zt + 7, faces(ISTRIA, .1, .16))
    out += poly(round_arch(face_pts(xa + .08, xb - .08, ym - .16, ym + .16, False), .2, .8, zt, zt + 5.6), "#5a4a3c")
    return out + hip_roof(xa + .08, xb - .08, ym - .16, ym + .16, zt + 7, 3, "#c4623f", o=.04)


def rio_bridge(a, b, yb):
    """Little stone footbridge over a side canal, joining two palazzi."""
    y0, y1, top = yb + .32, yb + .68, 2.6
    xa, xb = a - .08, b + .08
    face = [Q(xa, y1, top)] + [Q(xa + (xb - xa) * t, y1, -1 + 2.8 * math.sin(math.pi * t)) for t in (k / 8 for k in range(9))] + [Q(xb, y1, top)]
    out = poly([Q(xa, y0, top), Q(xb, y0, top), Q(xb, y1, top), Q(xa, y1, top)], "#ebe2d1") + poly(face, ISTRIA)
    return out + line(Q(xa, y1, top + 1.6), Q(xb, y1, top + 1.6), "#ffffff", 1) + line(Q(xa, y0, top + 1.6), Q(xb, y0, top + 1.6), "#ffffff", .8)


def gondola(rng, along_x=True, facing=1):
    """Black gondola with a red cushion, a silver ferro at the bow and a gondolier rowing at the stern."""
    ax, ay = (facing, 0) if along_x else (0, facing)
    px, py = (0, 1) if along_x else (1, 0)   # towards the visible side
    L, w = .46, .05

    def p(t, z, s=1):
        return D(ax * t * L + px * w * s, ay * t * L + py * w * s, z)

    ts = [k / 8 - 1 for k in range(17)]
    ztop = [1 + 1.5 * abs(t) ** 5 + .7 * max(t, 0) ** 6 for t in ts]
    zbot = [.15 + 1.1 * abs(t) ** 4 for t in ts]
    out = f'<ellipse cx="0" cy="1" rx="7" ry="1.8" fill="#0d3b38" opacity=".2"/>'
    out += poly([p(t, z, -1) for t, z in zip(ts, ztop)] + [p(t, z) for t, z in reversed(list(zip(ts, ztop)))], "#2c333b")
    out += poly([p(t, z) for t, z in zip(ts, ztop)] + [p(t, z) for t, z in reversed(list(zip(ts, zbot)))], "#15191e")
    bx, by = p(1, ztop[-1])
    out += f'<path d="M{bx:.1f} {by:.1f}v-2.6M{bx - .8 * facing:.1f} {by - 1:.1f}h{1.6 * facing:.1f}M{bx - .8 * facing:.1f} {by - 1.9:.1f}h{1.6 * facing:.1f}" stroke="#e5e7eb" stroke-width=".55"/>'
    cx, cy = p(.15, 1.1, 0)
    out += f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="1.6" ry=".7" fill="#b8322a"/>'
    gx, gy = p(-.72, 1.2, 0)
    hx, hy = gx + .8 * facing, gy - 4.6
    ox, oy = gx + 5.5 * facing, gy + 2.4
    out += (f'<g><animateTransform attributeName="transform" type="rotate" values="-9 {hx:.1f} {hy:.1f};11 {hx:.1f} {hy:.1f};-9 {hx:.1f} {hy:.1f}" '
            f'dur="2.6s" begin="-{rng.uniform(0, 2.6):.1f}s" repeatCount="indefinite"/>'
            f'<path d="M{hx:.1f} {hy:.1f}L{ox:.1f} {oy:.1f}" stroke="#8a6a44" stroke-width=".7"/></g>')
    out += (f'<path d="M{gx - .4:.1f} {gy:.1f}v-2.4M{gx + .4:.1f} {gy:.1f}v-2.4" stroke="#1f2937" stroke-width=".7"/>'
            f'<rect x="{gx - .9:.1f}" y="{gy - 5:.1f}" width="1.8" height="2.7" fill="#f8fafc"/>'
            f'<path d="M{gx - .9:.1f} {gy - 4.2:.1f}h1.8M{gx - .9:.1f} {gy - 3.2:.1f}h1.8" stroke="#1e3a8a" stroke-width=".4"/>'
            f'<circle cx="{gx:.1f}" cy="{gy - 5.8:.1f}" r=".9" fill="#e8b896"/>'
            f'<ellipse cx="{gx:.1f}" cy="{gy - 6.5:.1f}" rx="1.6" ry=".5" fill="#ecd48a"/>'
            f'<rect x="{gx - .7:.1f}" y="{gy - 7.3:.1f}" width="1.4" height=".8" fill="#ecd48a"/>'
            f'<rect x="{gx - .7:.1f}" y="{gy - 6.9:.1f}" width="1.4" height=".3" fill="#b91c1c"/>')
    return out


def vaporetto(along_x=True):
    """Water bus: white hull, cream cabin with a dark window band and a yellow stripe."""
    lx, ly = (.55, .14) if along_x else (.14, .55)
    out = '<ellipse cx="0" cy="1.4" rx="10" ry="2.6" fill="#0d3b38" opacity=".2"/>'
    out += box(-lx, lx, -ly, ly, -.2, 1.3, faces("#f4f3ef", .1, .2), q=D)
    out += poly([D(-lx, ly, .1), D(lx, ly, .1), D(lx, ly, .6), D(-lx, ly, .6)], "#2f3a44") if along_x else ""
    out += box(-lx * .78, lx * .62, -ly * .8, ly * .8, 1.3, 3.8, ("#ece7da", "#f2eee3", "#d5cfbf"), q=D)
    out += poly([D(-lx * .72, ly * .8, 2.1), D(lx * .56, ly * .8, 2.1), D(lx * .56, ly * .8, 3.1), D(-lx * .72, ly * .8, 3.1)], "#33424f") if along_x else ""
    out += poly([D(-lx * .78, ly * .8, 3.3), D(lx * .62, ly * .8, 3.3), D(lx * .62, ly * .8, 3.8), D(-lx * .78, ly * .8, 3.8)], "#e5b53a") if along_x else ""
    return out + box(lx * .64, lx * .9, -ly * .6, ly * .6, 1.3, 3.2, faces("#f4f3ef", .1, .2), q=D)


def moored_boat(x, y, rng, along_x=True):
    """A water taxi (varnished wood, white cabin) or a little sandolo tied up by a door."""
    lx, ly = (.3, .1) if along_x else (.1, .3)
    sx, sy = Q(x, y)
    taxi = rng.random() < .5
    out = box(-lx, lx, -ly, ly, -.2, .9, faces("#8b5a32" if taxi else "#5d6b78", .25, .2), q=D)
    out += poly([D(-lx * .85, -ly * .7, .9), D(lx * .85, -ly * .7, .9), D(lx * .85, ly * .7, .9), D(-lx * .85, ly * .7, .9)], "#b98455" if taxi else "#7b8896")
    if taxi:
        out += box(-lx * .45, lx * .2, -ly * .7, ly * .7, .9, 2.2, ("#ffffff", "#f1f5f9", "#cbd5e1"), q=D)
    return f'<g transform="translate({sx:.1f} {sy:.1f})">{out}</g>'


def bricola(x, y):
    """Cluster of wooden piles that marks a channel in the lagoon."""
    pts = [(x - .06, y), (x + .06, y - .03), (x, y + .06)]
    out = segs([(Q(px, py, -.6), Q(x, y, 8)) for px, py in pts], "#6b4a2f", 1.1, ' stroke-linecap="round"')
    return out + segs([(Q(x - .05, y, 5), Q(x + .05, y, 5))], "#2b2b2b", 1.2)


def rialto_week(active, n):
    """Week for the Grand Canal bridge: the one nearest mid-year with palazzi on both banks."""
    free = [i for i in range(n) if (i, 3) in active and (i, 4) in active]
    return min(free or range(n), key=lambda i: abs(i - n // 2))


# night: palazzo windows light up, reflections on the lagoon turn warm, the vaporetto's cabin is lit,
# and the campanile's golden finial stays bright
PANES = {**{s: "reflect" for s in STUCCO}, **{shade(s, -.2): "reflect" for s in STUCCO}, "#33424f": "shop"}


@fit
def render(weeks, info, hemisphere="north", seed=22, detail=0, mode="day"):
    """Venetian palazzi rise out of a teal lagoon, taller on busier days; quiet days stay open water
    with gondolas, a vaporetto, mooring poles, a campanile, a domed basilica and a Rialto-like bridge."""
    rng = random.Random(seed)
    n = len(weeks)
    X, Y = extent(n)
    level, _ = scale(weeks)
    day_lots = lots(weeks)
    best, second = landmarks(day_lots)
    active = {(i, d) for i, d, c, _, _ in day_lots if c}
    sts = streets(n)
    grd = box(-M, X + M, -M, Y + M, -6, 0, (LAGOON, "#4f9e93", "#43897f"))
    water = [(x + rng.uniform(.1, .9), y + rng.uniform(.1, .9)) for i, d, c, x, y in day_lots if not c]
    water += [(rng.uniform(-M, X + M), rng.uniform(4.05, 4 + AW - .05)) for _ in range(30)]
    water += [(rng.uniform(a + .05, b - .05), rng.uniform(-M, Y + M)) for a, b in sts for _ in range(3)]
    grd += multi([[Q(x, y), Q(x + .45, y), Q(x + .45, y + .03), Q(x, y + .03)] for x, y in water], "#e9fbf7", ' opacity=".35"')
    shimmer = "".join(
        f'<path d="M{sx:.1f} {sy:.1f}h3.2" stroke="#ffffff" stroke-width=".9" stroke-linecap="round" opacity=".45">'
        f'<animate attributeName="opacity" values="0;.95;0" dur="{rng.uniform(2, 3.4):.1f}s" begin="-{rng.uniform(0, 3):.1f}s" repeatCount="indefinite"/></path>'
        for sx, sy in (Q(*p) for p in rng.sample(water, min(60, len(water)))))
    rows, between = rows_init()
    for i, d, c, x, y in day_lots:
        delay = .3 + i * .03 + d * .015
        if (i, d) == best:
            body = rise(tag(campanile(x, y), "landmark", name="campanile"), x + .5, y + .5, delay, 1.2)
        elif (i, d) == second:
            body = rise(tag(basilica(x, y), "landmark", name="basilica"), x + .5, y + .5, delay, 1.1)
        elif c:
            x0, x1 = x + rng.uniform(.06, .16), x + 1 - rng.uniform(.06, .16)
            y0, y1 = y + rng.uniform(.14, .24), y + 1 - rng.uniform(.1, .18)
            body = rise(palazzo(x0, x1, y0, y1, level(c) + 1, rng, detail > 0), (x0 + x1) / 2, (y0 + y1) / 2, delay)
        elif (i, d - 1) in active and rng.random() < .3:
            body = moored_boat(x + .5, y + .3, rng)
        elif rng.random() < .05:
            body = bricola(x + .5, y + .5)
        else:
            continue
        rows[d].append((x, body))
    for k, (a, b) in enumerate(sts, 1):   # footbridges only where palazzi face each other across a side canal
        both = [j for j in range(7) if (4 * k - 1, j) in active and (4 * k, j) in active]
        if both:
            j = rng.choice(both)
            rows[j].append((a, rio_bridge(a, b, wy(j))))
    canal = (traffic((-M - .5, 4.12), (X + M + .5, 4.12), 3, 5, rng, lambda r: gondola(r, True, 1)) +
             traffic((X + M + .5, 4 + AW - .12), (-M - .5, 4 + AW - .12), 3, 5, rng, lambda r: gondola(r, True, -1)) +
             traffic((-M - .8, 4 + AW / 2), (X + M + .8, 4 + AW / 2), 1, 9, rng, lambda r: vaporetto()))
    ri = rialto_week(active, n)
    between[3] += [f'<g clip-path="url(#board)">{canal}</g>', rialto(wx(ri), 3.92, 4 + AW + .08)]
    rii = ""
    for a, b in rng.sample(sts, min(5, len(sts))):
        lane, down = (a + b) / 2, rng.random() < .5
        ends = [(lane, -M - .5), (lane, Y + M + .5)]
        rii += traffic(ends[0] if down else ends[1], ends[1] if down else ends[0], 1, 5, rng,
                       lambda r, f=(1 if down else -1): gondola(r, False, f))
    defs = board_clip(n) + PROPS + ('<radialGradient id="dome" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#e4ece7"/>'
                            '<stop offset="1" stop-color="#86a497"/></radialGradient>')
    body = (clouds(rng, 4, (30, 140)) + paint(grd + shimmer + f'<g clip-path="url(#board)">{rii}</g>', rows, between)
            + loop_birds(rng, 3, (140, 470), (40, 110)) + overlay(info, "#c0563b"))
    return slim(card(body, ("#d4ebf2", "#fdf6ea"), defs, look=look(mode, panes={VGLASS: "front", **PANES}, neon=["#f2c94c"])))
