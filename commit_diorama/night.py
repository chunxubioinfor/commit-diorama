"""Night look for the city themes: regrade the finished day scene and switch on the city's lights.

The day drawing code is untouched: a theme passes the look to card(), which relights the SVG before compaction.
Lights are found by colour role (listed by each theme: window glass, storefronts, paper screens, signs) and by
shape (lamp heads, lanterns, car shadows, beacons). Which windows are lit depends only on each pane's geometry,
so the same calendar always gives the same night.
"""
import hashlib
import random
import re

from .engine import FAINT, INK, LANG_COLORS, mix, shade, SUB, W

NIGHT = dict(mult=(.44, .44, .52), add=(8, 12, 34), desat=0, sky=("#0a1330", "#1f3160"), stars=52, moon=(492, 56, 11),
             warm=("#ffc75a", "#ffb04a", "#ffd88a"), cool=("#e6f0ff", "#9fe6df"), paper="#ffd9a0", crown="#fff1c9",
             share=(.3, .4))  # each building lights share[0] + share[1] * random of its windows


def look(mode, **spec):
    """The night look for a theme, or None for the day. spec: panes={glass colour: role}, neon=[colours that stay
    bright], soft=[colours that only dim a little, e.g. blossom], and any NIGHT key to override (e.g. warm)."""
    return {**NIGHT, "panes": {}, "neon": (), "soft": (), **spec} if mode == "night" else None

TEXT = {INK: "#e6edf3", SUB: "#9da7b3", FAINT: "#7d8590"}  # GitHub dark-mode text colours
BORDER = "#30363d"
_HEX = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
_PATH = re.compile(r'<path d="([^"]*)" fill="(#[0-9a-fA-F]{6})"([^>]*)/>')
_STROKE = re.compile(r' (?:stroke|stroke-width|stroke-linejoin|opacity)="[^"]*"')


def _rgb(c):
    c = c.lstrip("#")
    c = "".join(ch * 2 for ch in c) if len(c) == 3 else c
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def grade(c, look):
    r, g, b = _rgb(c)
    lum = .3 * r + .59 * g + .11 * b
    return "#%02x%02x%02x" % tuple(min(255, max(0, round((v + (lum - v) * look["desat"]) * m + a)))
                                   for v, m, a in zip((r, g, b), look["mult"], look["add"]))


def _h(*parts):
    return int(hashlib.md5("|".join(parts).encode()).hexdigest()[:8], 16) / 0xffffffff


def _glow(color, width=1.4):
    return f' stroke="{color}" stroke-opacity=".38" stroke-width="{width}" stroke-linejoin="round"'


class _Lights:
    """Splits window paths into lit and dark panes. Each building gets its own share of lit windows, each floor
    its own mood, and a handful of panes switch on and off slowly."""

    def __init__(self, look, panes, hold):
        self.look, self.panes, self.hold, self.blinks = look, panes, hold, 0

    def pane_color(self, sub, role):
        look = self.look
        if role == "shop":
            return look["warm"][2]
        if role == "reflect":
            return look["warm"][0]
        if role in ("paper", "crown"):
            return look[role]
        if role == "cool":
            return look["cool"][0]
        if look.get("lean"):  # one warm tone per face keeps very busy nights within the size budget
            return look["warm"][1] if role == "right" else look["warm"][0]
        k = _h(sub, "c")
        c = look["cool"][int(k * 100) % 2] if k < .12 else look["warm"][int(k * 100) % 2]
        return mix(c, "#000000", .12) if role == "right" else c

    def lit(self, sub, building):
        floor = re.match(r"M[\d.-]+ ([\d.-]+)", sub).group(1)
        share = self.look["share"][0] + self.look["share"][1] * _h(building)  # this building: by default 30-70 %
        mood = .45 + 1.1 * _h(building, floor[:-2] or "0")   # this floor: busier or quieter than the building
        return _h(sub) < min(.95, max(.08, share * mood))

    def __call__(self, m):
        d, fill, rest = m.group(1), m.group(2).lower(), m.group(3)
        role = self.panes.get(fill)
        if role is None:
            return m.group(0)
        if role == "reflect":  # a building's reflection on the water turns into the warm shimmer of its lit windows
            if " opacity=" not in rest:
                return m.group(0)
            return self.hold(f'<path d="{d}" fill="{self.look["warm"][0]}"{_STROKE.sub("", rest)} opacity=".13"/>')
        subs = re.findall(r"M[^M]*", d)
        always = role not in ("front", "right")
        groups, dark, out = {}, [], ""
        for s in subs:
            if always or self.lit(s, subs[0]):
                col = self.pane_color(s, role)
                if self.blinks < 28 and not always and _h(s, "b") < .035:  # someone switching a light on and off
                    self.blinks += 1
                    dur = 12 + 20 * _h(s, "d")
                    out += self.hold(f'<path d="{s}" fill="{col}"{_glow(col)}><animate attributeName="opacity" '
                                     f'values="1;1;.12;.12;1" keyTimes="0;.5;.56;.9;1" dur="{dur:.0f}s" '
                                     f'begin="-{dur * _h(s, "t"):.0f}s" repeatCount="indefinite"/></path>')
                else:
                    groups.setdefault(col, []).append(s)
            else:
                dark.append(s)
        base = _STROKE.sub("", rest)
        for col, ss in groups.items():
            out += self.hold(f'<path d="{"".join(ss)}" fill="{col}"{base}{_glow(col)}/>')
        return out + (f'<path d="{"".join(dark)}" fill="{fill}"{rest}/>' if dark else "")


def _sky(look, seed=7):
    rng, out = random.Random(seed), []
    for k in range(look["stars"]):
        x, y = rng.uniform(20, W - 20), rng.uniform(14, 150)
        if x > W - 330 and y < 180:  # keep the stats corner clear
            continue
        tw = (f'<animate attributeName="opacity" values="1;.25;1" dur="{rng.uniform(2.5, 5):.1f}s" '
              f'begin="-{rng.uniform(0, 4):.1f}s" repeatCount="indefinite"/>') if k % 6 == 0 else ""
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rng.choice((.6, .8, .8, 1.1))}" fill="#fff8e7" opacity=".85">{tw}</circle>')
    mx, my, mr = look["moon"]
    out.append(f'<circle cx="{mx}" cy="{my}" r="{mr * 3.2:.0f}" fill="url(#moonglow)"/><circle cx="{mx}" cy="{my}" r="{mr}" fill="#f6f1dc"/>'
               f'<circle cx="{mx - mr * .3:.1f}" cy="{my - mr * .2:.1f}" r="{mr * .22:.1f}" fill="#e4dec4"/>'
               f'<circle cx="{mx + mr * .35:.1f}" cy="{my + mr * .3:.1f}" r="{mr * .15:.1f}" fill="#e4dec4"/>')
    return "".join(out)


DEFS = ('<radialGradient id="lampglow"><stop offset="0" stop-color="#ffd27a" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="redglow"><stop offset="0" stop-color="#ff6a3d" stop-opacity=".6"/>'
        '<stop offset="1" stop-color="#ff6a3d" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="floodglow"><stop offset="0" stop-color="#f4f8ff" stop-opacity=".3"/>'
        '<stop offset="1" stop-color="#f4f8ff" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="moonglow"><stop offset="0" stop-color="#fff6d8" stop-opacity=".35"/>'
        '<stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></radialGradient>')
_CLOUD = re.compile(r'<g opacity="\.95"><animateTransform[^>]*/><ellipse[^>]*/><circle[^>]*/><circle[^>]*/></g>')


def _centre(d):
    nums = [float(v) for v in re.findall(r"-?\d+\.?\d*", d)]
    xs, ys = nums[0::2], nums[1::2]
    return sum(xs) / len(xs), sum(ys) / len(ys)


def relight(svg, look):
    """svg: a day scene before compaction; look: from look(), with the theme's panes, neon and soft colours."""
    panes = {k.lower(): v for k, v in look["panes"].items()}
    neon, soft = {c.lower() for c in look["neon"]}, {c.lower() for c in look["soft"]}
    keep = {}

    def hold(s):  # protect a fragment from the regrade
        key = f"\x00{len(keep)}\x00"
        keep[key] = s
        return key

    svg = _CLOUD.sub("", svg)  # no daytime clouds at night: nothing drifts behind the stats
    svg = re.sub(r"<(text|tspan)\b[^>]*>", lambda m: hold(_HEX.sub(
        lambda c: TEXT.get("#" + c.group(1).lower(), mix("#" + c.group(1).lower(), "#ffffff", .3)), m.group(0))), svg)
    svg = re.sub(r'<circle[^>]* r="5" fill="(#[0-9a-fA-F]{6})"/>',
                 lambda m: hold(m.group(0)) if m.group(1) in LANG_COLORS.values() else m.group(0), svg)
    # street lamps: a small halo and a faint pool, so they accompany the buildings instead of outshining them
    svg = re.sub(r'<circle cx="([\d.-]+)" cy="([\d.-]+)" r="1.4" fill="#fde68a"/>', lambda m: hold(
        f'<ellipse cx="{m.group(1)}" cy="{float(m.group(2)) + 11.4:.1f}" rx="6" ry="2.4" fill="#ffd27a" opacity=".14"/>'
        f'<circle cx="{m.group(1)}" cy="{m.group(2)}" r="6" fill="url(#lampglow)"/>' + m.group(0)), svg)
    # paper lanterns glow red-orange
    svg = re.sub(r'<ellipse cx="([\d.-]+)" cy="([\d.-]+)" rx="1.6" ry="2.1" fill="#e2412d"/>', lambda m: hold(
        f'<circle cx="{m.group(1)}" cy="{m.group(2)}" r="7" fill="url(#redglow)"/>'
        f'<ellipse cx="{m.group(1)}" cy="{m.group(2)}" rx="1.6" ry="2.1" fill="#ff7a4d"/>'), svg)
    svg = re.sub(r'<circle[^>]* r="1.6" fill="#ef4444">', lambda m: hold(m.group(0)), svg)
    # sign lettering glows white
    svg = re.sub(r'<path d="[^"]*" fill="#ffffff" opacity="\.9"/>', lambda m: hold(
        m.group(0).replace(' opacity=".9"', _glow("#ffffff", 1.2))), svg)
    # gondolas carry a small lantern on a pole
    svg = re.sub(r'<ellipse cx="([\d.-]+)" cy="([\d.-]+)" rx="1.6" ry=".7" fill="#b8322a"/>', lambda m: m.group(0) + hold(
        f'<path d="M{m.group(1)} {m.group(2)}v-3.4" stroke="#2c333b" stroke-width=".4"/>'
        f'<circle cx="{m.group(1)}" cy="{float(m.group(2)) - 3.6:.1f}" r="5" fill="url(#lampglow)"/>'
        f'<circle cx="{m.group(1)}" cy="{float(m.group(2)) - 3.6:.1f}" r=".8" fill="#ffd27a"/>'), svg)
    # cranes: a blinking red light on top of the mast
    svg = re.sub(r'<path d="M[\d.-]+ [\d.-]+L([\d.-]+) ([\d.-]+)" stroke="#e0a800" stroke-width="1.4"/>', lambda m: m.group(0) + hold(
        f'<circle cx="{m.group(1)}" cy="{m.group(2)}" r="6" fill="url(#redglow)"/><circle cx="{m.group(1)}" cy="{m.group(2)}" r="1.3" fill="#ff4d4d">'
        '<animate attributeName="opacity" values="1;.15;1" dur="1.6s" repeatCount="indefinite"/></circle>'), svg)
    # building sites are floodlit: a cool white pool on the safety net
    svg = re.sub(r'<path d="([^"]*)" fill="#34d399" opacity=".2"/>', lambda m: hold(
        '<circle cx="%.1f" cy="%.1f" r="15" fill="url(#floodglow)"/>' % _centre(m.group(1)) +
        m.group(0).replace('opacity=".2"', 'opacity=".38"')), svg)
    # cars: a soft pool of headlight under each one
    car = '<ellipse cx="0" cy="1.2" rx="4.5" ry="1.8" fill="#111827" opacity=".14"/>'
    svg = svg.replace(car, hold('<ellipse cx="0" cy="1.4" rx="6" ry="2.4" fill="#ffe3a0" opacity=".2"/>') + car)
    svg = _PATH.sub(_Lights(look, panes, hold), svg)
    def regrade(c):
        c = "#" + c.group(1).lower()
        return mix(c, "#ffffff", .08) if c in neon else shade(c, -.3) if c in soft else grade(c, look)
    svg = _HEX.sub(regrade, svg)
    for key, s in reversed(list(keep.items())):  # held fragments can contain earlier keys
        svg = svg.replace(key, s)
    return svg


def window_panes(glasses, shops=()):
    """{colour: role} for glass drawn with glaze(): front pane, right pane (shaded -0.15), storefronts."""
    out = {}
    for g in glasses:
        out[g], out[shade(g, -0.15)] = "front", "right"
    for g in shops:
        out[g], out[shade(g, -0.15)] = "shop", "shop"
    return out
