import datetime
import re
import unittest

from commit_diorama.data import summarize
from commit_diorama.themes.island import archipelago, common, farm

from .helpers import make_weeks, unclass

DAYS = [i / 365 for i in range(366)]


def rgb(c):
    return [int(c[k:k + 2], 16) for k in (1, 3, 5)]


def step(c1, c2):
    return max(abs(a - b) for a, b in zip(rgb(c1), rgb(c2)))


def forest(t, n=41):
    cs = [rgb(common.leaf(t, .6, p / (n - 1))) for p in range(n)]
    return [sum(c[k] for c in cs) / n for k in range(3)]


class Seasons(unittest.TestCase):
    def tearDown(self):
        common.set_hemisphere("north")

    def test_colours_change_gradually(self):
        """No colour jumps more than a few levels from one day to the next, across New Year too."""
        for f in (common.ground, common.pine_green):
            self.assertLessEqual(max(step(f(a), f(b)) for a, b in zip(DAYS, DAYS[1:])), 4)
        self.assertLessEqual(max(step(common.leaf(a, .7, .3), common.leaf(b, .7, .3)) for a, b in zip(DAYS, DAYS[1:])), 10)
        self.assertLessEqual(max(max(abs(a - b) for a, b in zip(forest(x), forest(y))) for x, y in zip(DAYS, DAYS[1:])), 6)
        self.assertLess(max(abs(common.snow_p(a) - common.snow_p(b)) for a, b in zip(DAYS, DAYS[1:])), 0.06)

    def test_calendar_of_seasons(self):
        self.assertGreater(common.snow_p(0.05), .9)
        self.assertEqual(common.snow_p(0.55), 0)
        self.assertGreater(common.blossom(0.285), .99)
        self.assertLess(common.blossom(0.6), .01)
        self.assertGreater(common.autumn(0.80), .9)
        self.assertEqual(common.autumn(0.5), 0)
        self.assertEqual(common.leaf_density(0.03), 0)
        self.assertEqual(common.leaf_density(0.5), 1)

    def test_southern_december_is_summer(self):
        december, june = datetime.date(2026, 12, 15), datetime.date(2026, 6, 15)
        common.set_hemisphere("north")
        north_june = common.year_t(june)
        self.assertGreater(common.snow_p(common.year_t(december)), .5)
        common.set_hemisphere("south")
        self.assertAlmostEqual(common.year_t(december), north_june, delta=0.01)
        self.assertEqual(common.snow_p(common.year_t(december)), 0)
        self.assertEqual([common.season_month(m) for m in (1, 7, 12)], [7, 1, 6])
        common.set_hemisphere("north")
        self.assertEqual([common.season_month(m) for m in (1, 7, 12)], [1, 7, 12])

    def test_one_block_per_slot_in_week_order(self):
        busy = make_weeks(lambda w, d: (w * d) % 5)
        cells = common.build_cells([busy[0][4:]] + busy[1:])
        self.assertEqual(len(cells), 53 * 7)
        self.assertEqual([c["i"] for c in cells], sorted(c["i"] for c in cells))


class Archipelago(unittest.TestCase):
    def test_bridges_follow_both_islets(self):
        """bob_y matches the bob() curve, and both ends of every bridge follow their own islet in every frame."""
        A = archipelago
        self.assertLess(abs(A.bob_y(0, 0)), 1e-6)
        self.assertLess(abs(A.bob_y(1.5, 0) + 1.5), 1e-6)
        self.assertLess(abs(A.bob_y(3, 0) + 3), 1e-6)
        self.assertLess(abs(A.bob_y(7.1, -1.35) - A.bob_y(1.1, -1.35)), 1e-9)
        weeks = make_weeks(lambda w, d: (w * d) % 5)
        svg = A.render(weeks, summarize(weeks, ["Python"]))
        islets = [float(b) for b in re.findall(
            r'<g transform="translate\(0 -?[\d.]+\)"><g><animateTransform [^>]*begin="(-?[\d.]+)s"', svg)]
        posts = re.findall(
            r'<path d="([^"]+)" fill="none" stroke="#6b4a32"[^>]*><animate attributeName="d" values="([^"]+)" dur="([\d.]+)s"', svg)
        self.assertEqual(len(posts), 2 * (len(islets) - 1))
        self.assertTrue(all(float(d) == A.BOB_DUR for *_, d in posts))
        nums = lambda d: [float(v) for v in re.findall(r"-?\d+\.?\d*", d)]
        for m, (base, values, _) in enumerate(posts[::2]):  # back posts: "M A0 L A8 M B0 L B8"
            b0 = nums(base)
            for q, frame in enumerate(values.split(";")):
                t, f = A.BOB_DUR * q / A.SAMPLES, nums(frame)
                self.assertLess(abs(f[1] - b0[1] - A.bob_y(t, islets[m])), .11)
                self.assertLess(abs(f[5] - b0[5] - A.bob_y(t, islets[m + 1])), .11)
        self.assertEqual(unclass(svg).count('stroke="#6b5b4b"'), len(islets))  # one month flag per islet


    def test_padding_never_makes_its_own_month(self):
        # calendar runs Thu 1 Jan 2026 .. Tue 29 Dec 2026: the first week is padded with December 2025,
        # the last week with 30 Dec .. 2 Jan 2027. Neither may become an islet (or crash the flag).
        weeks = make_weeks(lambda w, d: (w + d) % 3, n=53, start=datetime.date(2025, 12, 28))
        weeks[0], weeks[-1] = weeks[0][4:], weeks[-1][:3]
        svg = archipelago.render(weeks, summarize(weeks, []))
        months = re.findall(r">([A-Z]{3})</text>", svg)
        self.assertEqual(months, ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])

    def test_flag_stands_on_its_islet_early_in_a_month(self):
        # a calendar ending Thu 1 Jan leaves the JAN islet with rows 4-6 only; its flag must stand on row 4, not row 0
        isl = [{"i": 10, "j": j, "z": 3.0, "t": 0.0} for j in (4, 5, 6)]
        x, y = archipelago.P(10.5, 4.4, 3.0)
        cx, cy = map(float, re.search(r'<ellipse cx="([\d.-]+)" cy="([\d.-]+)"', archipelago.month_flag(isl, "JAN", 0)).groups())
        self.assertAlmostEqual(cx, x + 1, delta=0.11)
        self.assertAlmostEqual(cy, y + .4, delta=0.11)


class Farm(unittest.TestCase):
    def test_crop_calendar(self):
        busy = {"lv": 4, "h2": .9, "h3": .5, "snow": 0}
        calendar = [farm.farm_crop(dict(busy, t=t)) for t in (.05, .2, .3, .5, .7, .85, .97)]
        self.assertEqual(calendar, ["greens", "sprout", "tulip", "corn", "wheat", "stubble", "greens"])
        self.assertIsNone(farm.farm_crop(dict(busy, lv=0, t=.5)))

    def test_buildings_only_on_quiet_days(self):
        for weeks in (make_weeks(lambda w, d: (w * d) % 5), make_weeks(lambda w, d: 0), make_weeks(lambda w, d: 1)):
            cells = common.build_cells(weeks, 3, 7)
            for name, i, j, w, d in farm.farmstead(cells, len(weeks)):
                lot = [c for c in cells if i <= c["i"] < i + w and j <= c["j"] < j + d]
                self.assertEqual(len(lot), w * d, name)
                self.assertFalse(any(c["c"] for c in lot), name)
        full = common.build_cells(make_weeks(lambda w, d: 1), 3, 7)
        self.assertEqual(farm.farmstead(full, 53), [])  # no room on a busy year: skip, don't crash


if __name__ == "__main__":
    unittest.main()
