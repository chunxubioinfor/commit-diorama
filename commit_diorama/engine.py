"""Shared drawing helpers: colours, the card frame, clouds and the stats overlay."""
import math
import os
import re
from xml.sax.saxutils import escape

from .data import NOT_LANGUAGES


FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
W, H = 900, 480
OX, OY = 92, 82              # screen position of the calendar's back corner
U, V = (13.0, 5.5), (-7.0, 7.0)  # screen step for one week and one weekday
INK, SUB, FAINT = "#24292f", "#57606a", "#8c959f"
LANG_COLORS = {"Python": "#3572A5", "R": "#198CE7", "Jupyter Notebook": "#DA5B0B", "TeX": "#3D6117",
               "HTML": "#e34c26", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Nextflow": "#3ac486",
               "Shell": "#89e051", "CSS": "#663399", "Perl": "#0298c3"}


# ---------- annotation (video tooling only; off by default) ----------

_plain = False  # set while fit() measures, so the detail level is always chosen on the normal output


def annotating():
    """COMMIT_DIORAMA_ANNOTATE=1 wraps meaningful artwork in <g data-kind="..."> groups (with ground anchors) and
    skips compaction so those groups survive. Used by the promo-video tooling; normal output is unchanged."""
    return not _plain and os.environ.get("COMMIT_DIORAMA_ANNOTATE") == "1"


def tag(content, kind, **data):
    """content as-is, or wrapped in a data-kind group with data-* attributes when annotating."""
    if not annotating():
        return content
    attrs = "".join(f' data-{k}="{v:.1f}"' if isinstance(v, float) else f' data-{k}="{v}"' for k, v in data.items())
    return f'<g data-kind="{kind}"{attrs}>{content}</g>'


# ---------- drawing ----------

def mix(c1, c2, t):
    rgb = [round(int(c1[i:i + 2], 16) * (1 - t) + int(c2[i:i + 2], 16) * t) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(rgb)


def shade(c, f):
    """f > 0 lightens towards white, f < 0 darkens towards black."""
    return mix(c, "#ffffff", f) if f > 0 else mix(c, "#000000", -f)


def ramp(colors, t):
    t = min(max(t, 0), 1) * (len(colors) - 1)
    i = min(int(t), len(colors) - 2)
    return mix(colors[i], colors[i + 1], t - i)


def faces(base, light=0.42, dark=0.13):
    """(top, left, right) face colours for light coming from the upper left."""
    return shade(base, light), base, shade(base, -dark)


def height(c, cmax, low, span):
    return low + (span * (c / cmax) ** 0.55 if c else 0)


def clouds(rng, n, ys, scale=1.0, w=W):
    out = []
    for _ in range(n):
        s, y, dur = rng.uniform(.8, 1.25) * scale, rng.uniform(*ys), rng.uniform(70, 110)
        out.append(
            f'<g opacity=".95"><animateTransform attributeName="transform" type="translate" values="-80 {y:.0f};{w + 80} {y:.0f}" '
            f'dur="{dur:.0f}s" begin="-{rng.uniform(0, dur):.0f}s" repeatCount="indefinite"/>'
            f'<ellipse cx="0" cy="0" rx="{24 * s:.1f}" ry="{7 * s:.1f}" fill="#fff"/>'
            f'<circle cx="{-9 * s:.1f}" cy="{-5 * s:.1f}" r="{8 * s:.1f}" fill="#fff"/>'
            f'<circle cx="{6 * s:.1f}" cy="{-8 * s:.1f}" r="{11 * s:.1f}" fill="#fff"/></g>')
        out[-1] = tag(out[-1], "cloud", y=float(y), dur=float(dur))
    return "".join(out)


def overlay(info, accent):
    """Stats in the empty upper-right corner, languages in the lower-left one."""
    x = W - 36
    stats = (f'<text x="{x}" y="74" text-anchor="end" font-size="46" font-weight="700" letter-spacing="-1.5" fill="{accent}">{info["total"]:,}</text>'
             f'<text x="{x}" y="98" text-anchor="end" font-size="13" fill="{SUB}">{escape(info.get("label", "contributions in the last year"))}</text>'
             f'<text x="{x}" y="138" text-anchor="end" font-size="12" fill="{FAINT}">longest streak '
             f'<tspan font-size="17" font-weight="600" fill="{INK}">{info["streak"]} days</tspan></text>'
             f'<text x="{x}" y="164" text-anchor="end" font-size="12" fill="{FAINT}">best day · {info["best_date"]} '
             f'<tspan font-size="17" font-weight="600" fill="{INK}">{info["best"]}</tspan></text>')
    chips, cx = [], 36
    for lang in info["langs"]:
        if lang in NOT_LANGUAGES:  # data files saved before notebooks were filtered out
            continue
        chips.append(f'<circle cx="{cx + 5}" cy="{H - 34}" r="5" fill="{LANG_COLORS.get(lang, FAINT)}"/>'
                     f'<text x="{cx + 15}" y="{H - 29.5}" font-size="13" fill="{SUB}">{escape(lang)}</text>')
        cx += 30 + 7.4 * len(lang)
    langs = (f'<text x="36" y="{H - 58}" font-size="11" letter-spacing="1.5" fill="{FAINT}">MOST USED</text>' + "".join(chips)
             if chips else "")
    return stats + langs


# ---------- size budget ----------

BUDGET_BYTES, BUDGET_ANIMATIONS = 900_000, 1500


def fit(render):
    """Full detail whenever the file fits the budget; a lighter `detail` level only for very busy calendars."""
    def fitted(weeks, info, hemisphere="north", **kw):
        global _plain
        wanted, _plain = annotating(), True
        try:
            for detail in range(3):
                svg = render(weeks, info, hemisphere, detail=detail, **kw)
                if len(svg) < BUDGET_BYTES and svg.count("<animate") <= BUDGET_ANIMATIONS:
                    break
        finally:
            _plain = False
        return render(weeks, info, hemisphere, detail=detail, **kw) if wanted else svg
    fitted.__doc__ = render.__doc__
    return fitted


# ---------- output compaction: same picture, fewer bytes ----------

_TOKEN = re.compile(r"[A-Za-z]|-?(?:\d+\.?\d*|\.\d+)")
_ATTR = re.compile(r' ([\w-]+)="([^"]*)"')
_PATH = re.compile(r'<path((?: [\w-]+="[^"]*")*)/>')
_RUN = re.compile(r'(?:<path(?: [\w-]+="[^"]*")*/>)+')
_SHAPE = re.compile(r'<(path|rect|circle|ellipse|line)((?: [\w-]+="[^"]*")*)/>')
_MERGEABLE = {"fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin"}
_STYLABLE = _MERGEABLE | {"opacity", "fill-opacity", "stroke-opacity"}


def _subpaths(d):
    """'M1 2L3 4Z...' -> [[closed, [(x, y), ...]], ...] in integer tenths; None if d uses other commands."""
    subs, nums, cmd = [], [], None
    for tok in _TOKEN.findall(d) + ["M"]:
        if not tok.isalpha():
            t = round(float(tok) * 10)
            if abs(float(tok) * 10 - t) > 1e-6:
                return None
            nums.append(t)
            continue
        if cmd in ("M", "L"):
            if not nums or len(nums) % 2:
                return None
            pts = list(zip(nums[::2], nums[1::2]))
            if cmd == "M":
                subs.append([False, pts])
            elif subs and not subs[-1][0]:
                subs[-1][1].extend(pts)
            else:
                return None
        elif nums:
            return None
        if tok == "Z":
            if not subs or subs[-1][0] or cmd == "Z":
                return None
            subs[-1][0] = True
        elif tok not in ("M", "L"):
            return None
        cmd, nums = tok, []
    return subs or None


def _num(t):
    q, r = divmod(abs(t), 10)
    return ("-" if t < 0 else "") + (str(q) if not r else (str(q) if q else "") + "." + str(r))


def _encode(subs):
    """Relative path data from absolute tenths: exact, so nothing drifts."""
    out, cx, cy = [], 0, 0
    for closed, pts in subs:
        out.append("m")
        last = ""
        for x, y in pts:
            for s in (_num(x - cx), _num(y - cy)):
                if last and not (s[0] == "-" or (s[0] == "." and "." in last)):
                    out.append(" ")
                out.append(s)
                last = s
            cx, cy = x, y
        if closed:
            out.append("z")
            cx, cy = pts[0]
    return "".join(out)


def _merge_key(rest, subs):
    """Style key for joining neighbouring paths, or None when joining could change the picture."""
    a = dict(rest)
    if not set(a) <= _MERGEABLE or any("url(" in v for v in a.values()):
        return None  # gradients follow each shape's own box; opacity would blend overlaps differently
    if a.get("fill") == "none":
        return tuple(rest) if a.get("stroke", "none") != "none" else None
    if a.get("stroke", "none") != "none" or len(subs) != 1 or not subs[0][0]:
        return None  # a stroke under a later fill, or intended holes, would render differently once joined
    return tuple(rest)


def _clockwise(pts):
    """Same winding for every joined polygon, so overlaps fill instead of cancelling into holes."""
    area = math.fsum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return pts if area >= 0 else pts[::-1]


_EVERYWHERE = (-10 ** 9, -10 ** 9, 10 ** 9, 10 ** 9)


def _box(subs, pad):
    xs = [x for _, pts in subs for x, _ in pts]
    ys = [y for _, pts in subs for _, y in pts]
    return min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad


def _apart(a, b):
    return a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1]


def _paths(run, depth=40):
    """Re-encode a run of sibling self-closing paths and join same-style shapes into one path.

    A shape only moves past shapes it cannot touch (bounding boxes 1px apart), so the paint order
    of anything that overlaps is unchanged."""
    items = []  # [merge key or None, subs, box, other attributes] or [None, None, box, raw tag]
    for m in _PATH.finditer(run):
        attrs = _ATTR.findall(m.group(1))
        d = dict(attrs).get("d")
        subs = _subpaths(d) if d else None
        rest = [(k, v) for k, v in attrs if k != "d"]
        key = _merge_key(rest, subs) if subs else None
        if key is None:
            box = _box(subs, 10 + 10 * float(dict(rest).get("stroke-width", 1))) if subs else _EVERYWHERE
            items.append([None, subs, box, rest] if subs else [None, None, box, m.group(0)])
            continue
        stroke = dict(rest).get("fill") == "none"
        subs = subs if stroke else [[True, _clockwise(subs[0][1])]]
        box = _box(subs, 10 + (10 * float(dict(rest).get("stroke-width", 1)) if stroke else 0))
        target = None
        for j in range(len(items) - 1, max(-1, len(items) - 1 - depth), -1):
            if items[j][0] != key:
                continue
            between = items[j + 1:]
            if all(_apart(box, it[2]) for it in between):
                target = items[j]  # paint this shape earlier, with its group
            elif all(_apart(items[j][2], it[2]) for it in between):
                target = items.pop(j)  # paint the group later, with this shape
                items.append(target)
            break
        if target is None:
            items.append([key, list(subs), box, list(key)])
        else:
            target[1].extend(subs)
            g = target[2]
            target[2] = (min(g[0], box[0]), min(g[1], box[1]), max(g[2], box[2]), max(g[3], box[3]))
    return items


def _shape(item):
    """(style, path data drawn from the shape's own first point): equal for copies of one shape."""
    (x0, y0) = item[1][0][1][0]
    moved = [[closed, [(x - x0, y - y0) for x, y in pts]] for closed, pts in item[1]]
    return tuple(item[3]), _encode(moved)


def _reuse(svg):
    """Join and re-encode every run of paths; shapes repeated across the picture become <use> copies."""
    runs = [(m.span(), _paths(m.group(0))) for m in _RUN.finditer(svg)]
    counts = {}
    for _, items in runs:
        for it in items:
            if it[1]:
                it.append(_shape(it))
                counts[it[4]] = counts.get(it[4], 0) + 1
    ids, defs, out, pos = {}, [], [], 0
    for (start, end), items in runs:
        out.append(svg[pos:start])
        pos = end
        for it in items:
            if not it[1]:
                out.append(it[3])
                continue
            style, rel = it[4]
            attrs = "".join(f' {k}="{v}"' for k, v in style)
            tag = f'<path d="{_encode(it[1])}"{attrs}/>'
            x, y = (_num(v) for v in it[1][0][1][0])
            if it[4] not in ids:
                name = "_" + _class_name(len(ids))
                use_len = 22 + len(name) + len(x) + len(y)
                if counts[it[4]] * (len(tag) - use_len) <= len(tag) + len(name) + 6:
                    out.append(tag)
                    continue  # not repeated enough to pay for a definition
                ids[it[4]] = name
                defs.append(f'<path id="{name}" d="{rel}"{attrs}/>')
            out.append(f'<use href="#{ids[it[4]]}" x="{x}" y="{y}"/>')
    out.append(svg[pos:])
    return "".join(out), "".join(defs)


def _class_name(i):
    letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    name = letters[i % 52]
    while i >= 52:
        i //= 52
        name += letters[i % 52]
    return name


def _classes(svg):
    """Move repeated style attributes of unanimated shapes into CSS classes."""
    def style_of(attrs):
        if ' class="' in attrs or ' style="' in attrs:
            return ()
        return tuple((k, v) for k, v in _ATTR.findall(attrs) if k in _STYLABLE)

    counts = {}
    for m in _SHAPE.finditer(svg):
        st = style_of(m.group(2))
        if st:
            counts[st] = counts.get(st, 0) + 1
    names, rules = {}, []
    for st, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        name = _class_name(len(names))
        attr_len = sum(len(k) + len(v) + 4 for k, v in st)
        if n * (attr_len - len(name) - 9) > attr_len + len(name) + 3:  # only when the rule pays for itself
            names[st] = name
            rules.append(f".{name}{{{';'.join(f'{k}:{v}' for k, v in st)}}}")
    if not names:
        return svg

    def swap(m):
        st = style_of(m.group(2))
        if st not in names:
            return m.group(0)
        rest = "".join(f' {k}="{v}"' for k, v in _ATTR.findall(m.group(2)) if k not in _STYLABLE)
        return f'<{m.group(1)} class="{names[st]}"{rest}/>'

    svg = _SHAPE.sub(swap, svg)
    head = svg.index(">") + 1
    return svg[:head] + "<style>" + "".join(rules) + "</style>" + svg[head:]


def compact(svg):
    """Shrink the SVG without changing what it shows."""
    if annotating():  # merging paths across groups would dissolve the annotated groups
        return svg
    svg, defs = _reuse(svg)
    svg = _classes(svg)  # before the definitions go in, so reused shapes keep their own attributes
    head = svg.index(">") + 1
    return svg[:head] + (f"<defs>{defs}</defs>" if defs else "") + svg[head:]


def card(body, bg, defs="", w=W, h=H, look=None):
    """look: a night look (commit_diorama.night.look) relights the finished day scene; None keeps the day."""
    inner, idefs, sky, border = body, defs, bg, "#d0d7de"
    if look:
        from . import night
        inner, idefs = night._sky(look) + night.relight(body, look), night.relight(defs, look) + night.DEFS
        sky, border = look["sky"], night.BORDER
    svg = compact(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">'
            f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky[0]}"/>'
            f'<stop offset="1" stop-color="{sky[1]}"/></linearGradient>'
            f'<clipPath id="clip"><rect width="{w}" height="{h}" rx="18"/></clipPath>{idefs}</defs>'
            f'<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="url(#bg)"/>{inner}</g>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{border}" stroke-opacity=".7"/></svg>')
    if look and len(svg) >= BUDGET_BYTES and not look.get("lean"):  # very busy calendars: plainer window colours
        return card(body, bg, defs, w, h, {**look, "lean": True})
    return svg
