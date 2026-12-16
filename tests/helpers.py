"""Shared test data: synthetic calendars and the demo fixture."""
import datetime
import json
import os
import re

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "demo.json")
SNAPSHOTS = os.path.join(os.path.dirname(__file__), "snapshots.json")


def make_weeks(fn, n=53, start=datetime.date(2025, 12, 14)):
    """n weeks starting on a Sunday; fn(week, weekday) gives the day's count."""
    return [[(d, fn(w, d), str(start + datetime.timedelta(7 * w + d))) for d in range(7)] for w in range(n)]


def unclass(svg):
    """Put CSS-class styles back as attributes, so tests can match on fill="..." and friends."""
    rules = dict(re.findall(r"\.(\w+)\{([^}]*)\}", svg))

    def expand(m):
        return "".join(f' {k}="{v}"' for k, v in (p.split(":", 1) for p in rules[m.group(1)].split(";")))
    return re.sub(r' class="(\w+)"', expand, svg)


def demo():
    with open(FIXTURE, encoding="utf-8") as f:
        saved = json.load(f)
    return saved["weeks"], saved["info"]


def edge_cases():
    busy = make_weeks(lambda w, d: (w * d) % 5)
    new = make_weeks(lambda w, d: d % 2, n=2, start=datetime.date(2026, 11, 29))
    return {
        "quiet year": make_weeks(lambda w, d: 0),
        "partial first week": [busy[0][4:]] + busy[1:],
        "one huge day": make_weeks(lambda w, d: 5000 if (w, d) == (30, 2) else (w + d) % 3),
        "two-week-old account": [new[0][3:], new[1][:2]],
        "every day busy": make_weeks(lambda w, d: (3, 8, 15, 25, 40, 70)[(w * 7 + d) * 5 % 6]),
        "every day heavy": make_weeks(lambda w, d: 60 + (w * 31 + d * 17) % 41),
    }
