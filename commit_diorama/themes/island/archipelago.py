"""Archipelago: one floating islet per month, joined by rope bridges, with month flags and props."""
import math
import random

from ...engine import card, clouds, overlay, OX, OY, tag
from .common import (
    block, bob, build_cells, circ, depth, interp, P, PAINT, paint_tile, particles, plant, poly,
    prop, season_month, set_hemisphere, setview, snow_p, SOIL_DEFS, STRATA_DEFS, VIEW)


# ---------- archipelago, one islet per month ----------

MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
BOB_DUR, BOB_AMP, SAMPLES = 6.0, 3.0, 12  # every islet bobs with the same period, so bridges can follow both ends


def ease(x):
    """y of cubic-bezier(0.45, 0, 0.55, 1) at x: the keySplines bob() uses."""
    lo, hi = 0.0, 1.0
    for _ in range(30):
        s = (lo + hi) / 2
        if 3 * (1 - s) ** 2 * s * .45 + 3 * (1 - s) * s * s * .55 + s ** 3 < x:
            lo = s
        else:
            hi = s
    s = (lo + hi) / 2
    return 3 * (1 - s) * s * s + s ** 3


def bob_y(t, begin, amp=BOB_AMP, dur=BOB_DUR):
    """Vertical offset of a bob(amp, dur, begin) group at document time t."""
    f = ((t - begin) % dur) / dur
    return -amp * (ease(2 * f) if f < .5 else 1 - ease(2 * f - 1))


def bridge(a, b, oa, ob, j=3):
    """Plank bridge between two islets; oa/ob = (lift, bob begin) of each, so each end rides its own islet."""
    ra = [c for c in a if c["j"] == j] or a
    rb = [c for c in b if c["j"] == j] or b
    ea, eb = max(ra, key=lambda c: c["i"]), min(rb, key=lambda c: c["i"])
    i0, z0, i1, z1 = ea["i"] + 1, ea["z"], eb["i"], eb["z"]
    n = max(4, int((i1 - i0) * 4))

    def geom(dya, dyb):
        def pt(f, jj, dz=0.0, sag=3.0):
            x, y = P(i0 + (i1 - i0) * f, jj, z0 + (z1 - z0) * f - sag * math.sin(math.pi * f) + dz)
            return f"{x:.1f} {y + (1 - f) * dya + f * dyb:.1f}"

        planks = [(s + .5) / n for s in range(n)]
        hand = lambda jj: ("M" + "L".join(pt(s / 8, jj, 6.5, 4.5) for s in range(9)) +  # handrail sags more than the deck
                           "".join(f"M{pt(f, jj, 6.5, 4.5)}L{pt(f, jj)}" for f in planks[1::2]))
        posts = lambda jj: "".join(f"M{pt(f, jj)}L{pt(f, jj, 8)}" for f in (0, 1))
        deck = lambda dz: "".join(f"M{pt(f, j + .14, dz)}L{pt(f, j + .86, dz)}" for f in planks)
        return [hand(j + .14), posts(j + .14), deck(-1.1), deck(0), hand(j + .86), posts(j + .86)]

    k = VIEW["s"]
    styles = [f'stroke="#7a5a3e" stroke-width="{.75 * k:.2f}"', f'stroke="#6b4a32" stroke-width="{1.7 * k:.2f}" stroke-linecap="round"',
              f'stroke="#8a5d3a" stroke-width="{2.1 * k:.2f}"', f'stroke="#d3a26c" stroke-width="{2.1 * k:.2f}"',
              f'stroke="#7a5a3e" stroke-width="{.75 * k:.2f}"', f'stroke="#6b4a32" stroke-width="{1.7 * k:.2f}" stroke-linecap="round"']
    frames = [geom(oa[0] + bob_y(t, oa[1]), ob[0] + bob_y(t, ob[1])) for t in (BOB_DUR * q / SAMPLES for q in range(SAMPLES + 1))]
    base = geom(oa[0], ob[0])  # resting pose, for viewers that don't animate
    return "".join(f'<path d="{base[q]}" fill="none" {st}><animate attributeName="d" values="{";".join(f[q] for f in frames)}" '
                   f'dur="{BOB_DUR}s" repeatCount="indefinite"/></path>' for q, st in enumerate(styles))


def dangles(isl, rng, winter):
    """Roots, or icicles in winter, hanging from the islet's front rock."""
    front = [c for c in isl if c["j"] == 6]
    out = []
    for c in rng.sample(front, min(len(front), 4 if winter else 2)):
        x, y = P(c["i"] + rng.uniform(.25, .75), 7, c["z0"])
        if winter:
            for dx in (-1.6, 1.4):
                ln = rng.uniform(3.5, 7) * VIEW["s"]
                out.append(poly([(x + dx - 1, y - .4), (x + dx + 1, y - .4), (x + dx + .2, y + ln)], "#eef7fc", ' stroke="#b6d1e4" stroke-width=".35"'))
        else:
            dx, ln = rng.uniform(-5, 5), rng.uniform(9, 17)
            out.append(f'<path d="M{x:.1f} {y - .5:.1f}q{dx:.1f} {ln * .5:.1f} {dx * .3:.1f} {ln:.1f}" fill="none" stroke="#6b4a2e" stroke-width=".9" opacity=".7"/>')
    return "".join(out)


def trickle(c):
    """A tiny waterfall: the pond on cell c spills over the front edge and falls into the sky."""
    i, z, z0 = c["i"], c["z"], c["z0"]
    xa, ya = P(i + .36, 7, z0)
    xb, yb = P(i + .64, 7, z0)
    x0, y0 = P(i + .5, 7, z - .3)
    xm, ym = P(i + .5, 7, z0)
    return (poly([P(i + .36, 7, z - .3), P(i + .64, 7, z - .3), (xb, yb), (xa, ya)], "url(#pond)") +
            poly([(xa, ya), (xb, yb), (xb, yb + 34), (xa, ya + 34)], "url(#fall)") +
            f'<path d="M{x0:.1f} {y0:.1f}L{xm:.1f} {ym:.1f}L{xm:.1f} {ym + 32:.1f}" fill="none" stroke="#fff" stroke-width=".9" '
            'stroke-opacity=".8" stroke-dasharray="4 7" stroke-linecap="round"><animate attributeName="stroke-dashoffset" '
            'values="11;0" dur=".7s" repeatCount="indefinite"/></path>')


def prop_spot(isl, ci):
    """A cell near the middle of the islet's front rows (so trees don't hide it) with at most flowers or a rock, for its prop."""
    free = [c for c in isl if c["j"] >= 3 and not c.get("pond") and (plant(c) or ("rock",))[0] in ("rock", "flowers")]
    return min(free, key=lambda c: abs(c["i"] - ci) + 2 * (6 - c["j"]), default=None)


LABEL_TINT = [(0.04, "#5b7fae"), (0.29, "#c56b98"), (0.50, "#4a9655"), (0.74, "#c56a2a"), (0.88, "#9c7552")]


def month_flag(isl, text, m):
    """A pennant on a slim pole planted at the islet's back corner, gently waving."""
    back = min(c["j"] for c in isl)
    c = max((c for c in isl if c["j"] == back), key=lambda c: c["i"])
    x, y = P(c["i"] + .5, back + .4, c["z"])  # on the islet's back row, which isn't row 0 early in a month
    col = interp(LABEL_TINT, math.fsum(c["t"] for c in isl) / len(isl), cyclic=True)
    top, w, h = y - 27, 25, 10.5
    flat = f"M{x:.1f} {top:.1f}C{x + 7:.1f} {top - 1.4:.1f} {x + 14:.1f} {top + 1.4:.1f} {x + w:.1f} {top:.1f}L{x + w - 3:.1f} {top + h / 2:.1f}L{x + w:.1f} {top + h:.1f}C{x + 14:.1f} {top + h + 1.4:.1f} {x + 7:.1f} {top + h - 1.4:.1f} {x:.1f} {top + h:.1f}Z"
    wave = f"M{x:.1f} {top:.1f}C{x + 7:.1f} {top + 1.4:.1f} {x + 14:.1f} {top - 1.4:.1f} {x + w:.1f} {top + .6:.1f}L{x + w - 3:.1f} {top + h / 2 + .4:.1f}L{x + w:.1f} {top + h + .6:.1f}C{x + 14:.1f} {top + h - 1.4:.1f} {x + 7:.1f} {top + h + 1.4:.1f} {x:.1f} {top + h:.1f}Z"
    return (f'<ellipse cx="{x + 1:.1f}" cy="{y + .4:.1f}" rx="2" ry=".8" fill="#3d3a1c" opacity=".2"/>'
            f'<path d="M{x:.1f} {y:.1f}V{top - 1:.1f}" stroke="#6b5b4b" stroke-width=".9" stroke-linecap="round"/>{circ(x, top - 1.4, .9, "#e8c35a")}'
            f'<path d="{flat}" fill="{col}"><animate attributeName="d" values="{flat};{wave};{flat}" dur="{2.2 + .2 * (m % 3):.1f}s" repeatCount="indefinite"/></path>'
            f'<text x="{x + 10.6:.1f}" y="{top + 7.6:.1f}" text-anchor="middle" font-size="6.6" font-weight="700" letter-spacing=".6" fill="#fff">{text}</text>')


def render(weeks, info, hemisphere="north", seed=14, gap=1.55, scale=0.78):
    set_hemisphere(hemisphere)
    rng = random.Random(seed)
    setview(scale, OX - 6, OY + 4)
    cells = build_cells(weeks)
    real = {}  # padding outside the calendar joins its week's nearest real day, never a month islet of its own
    for c in cells:
        if not c["pad"]:
            real.setdefault(c["i"], []).append((c["j"], (c["day"].year, c["day"].month)))
    keys = []
    for c in cells:
        key = min(real[c["i"]], key=lambda r: abs(r[0] - c["j"]))[1] if c["pad"] else (c["day"].year, c["day"].month)
        if key not in keys:
            keys.append(key)
        c["m"] = keys.index(key)
        c["i"] += c["m"] * gap  # push each month along the diagonal, opening a channel of sky
    islets = [[c for c in cells if c["m"] == m] for m in range(len(keys))]
    motion = [(rng.uniform(-5, 4), -m * 1.35) for m in range(len(islets))]  # (lift px, bob begin) per islet
    parts = []
    for m, isl in enumerate(islets):
        month = keys[m][1]
        weather = season_month(month)
        ci = math.fsum(c["i"] for c in isl) / len(isl)
        reach = max(abs(c["i"] - ci) for c in isl) + 1
        thick = rng.uniform(.75, 1.3)
        for c in isl:  # the deeper the rock under the islet's middle, the more it reads as a floating chunk
            far = min(1, math.hypot((c["i"] - ci) / reach, (c["j"] - 3) / 4.2))
            c["z0"] = -(7 + 20 * thick * (1 - far) ** .8 + 5 * c["h"])
        fall = None
        if weather in (4, 7):
            quiet = [c for c in isl if c["j"] == 6 and not c["c"]]
            if quiet:
                fall = min(quiet, key=lambda c: abs(c["i"] - ci - 1))
                fall["pond"] = True
        spot = prop_spot(isl, ci)
        rock = "".join(block(c["i"], c["i"] + 1, c["j"], c["j"] + 1, c["z0"], -4, ("#000", "url(#strataL)", "url(#strataR)"))
                       for c in sorted(isl, key=depth))
        land = []
        for c in sorted(isl, key=depth):
            land.append(paint_tile(c, -4))
            p = plant(c)
            if c is spot:  # the prop takes the place of any flowers or rock
                land.append(prop(weather, c))
            elif p:
                land.append(PAINT[p[0]](*P(c["i"] + .5, c["j"] + .5, c["z"]), p[1] * scale, c))
        winter = snow_p(math.fsum(c["t"] for c in isl) / len(isl)) > .5
        body = (rock + dangles(isl, rng, winter) + "".join(land) + (trickle(fall) if fall else "") +
                particles(isl, rng, density=.3) + month_flag(isl, MONTHS[month - 1], m))
        lift, begin = motion[m]
        parts.append(tag(f'<g transform="translate(0 {lift:.1f})">{bob(body, BOB_AMP, BOB_DUR, begin)}</g>', "islet",
                         month=MONTHS[month - 1], begin=float(begin), lift=float(lift)))
        if m + 1 < len(islets):
            parts.append(bridge(isl, islets[m + 1], motion[m], motion[m + 1]))
    setview()
    body = clouds(rng, 4, (200, 330), 1.0) + "".join(parts) + overlay(info, "#3f8f5f")
    return card(body, ("#d2e8fa", "#f7f3ea"), SOIL_DEFS + STRATA_DEFS)
