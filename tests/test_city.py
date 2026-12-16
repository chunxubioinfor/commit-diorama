import unittest

from commit_diorama.themes.city import common, medieval, metropolis, venice

from .helpers import make_weeks

BUSY = make_weeks(lambda w, d: (w * d) % 7 + (30 if w == 50 and d == 3 else 0))
QUIET = make_weeks(lambda w, d: 0)


class Layout(unittest.TestCase):
    def test_zoning_follows_activity(self):
        self.assertEqual([metropolis.zone(lv) for lv in range(5)], ["park", "house", "shop", "midrise", "tower"])

    def test_streets_and_lots(self):
        """A cross street after every 4 weeks, the avenue between weekday 3 and 4, lots never overlap."""
        self.assertEqual(common.wx(3) + 1 + common.RW, common.wx(4))
        self.assertEqual(common.wx(4) + 1, common.wx(5))
        self.assertEqual(common.wy(3) + 1 + common.AW, common.wy(4))
        self.assertEqual(len(common.streets(53)), 13)
        self.assertTrue(all(b - a == common.RW for a, b in common.streets(53)))
        xs = sorted(common.wx(i) for i in range(53))
        self.assertTrue(all(b - a >= 1 for a, b in zip(xs, xs[1:])))

    def test_landmarks(self):
        self.assertEqual(common.landmarks(common.lots(BUSY))[0], (50, 3))
        self.assertEqual(common.landmarks(common.lots(QUIET)), [None, None])


class Venice(unittest.TestCase):
    def test_grand_canal_bridge_lands_on_both_banks(self):
        active = {(10, 3), (10, 4), (40, 3), (40, 4), (26, 3)}
        self.assertIn(venice.rialto_week(active, 53), (10, 40))
        self.assertEqual(venice.rialto_week(set(), 53), 26)


class Medieval(unittest.TestCase):
    def test_fields_and_churches(self):
        self.assertEqual(medieval.field_of(0, 0), medieval.field_of(2, 2))
        self.assertEqual(medieval.field_of(3, 5), medieval.field_of(5, 4))
        level, _ = common.scale(BUSY)
        chapels = medieval.churches(common.lots(BUSY), level)
        self.assertEqual(len({i // 4 for i, _ in chapels}), len(chapels))  # at most one church per 4-week block
        self.assertLessEqual(len(medieval.windmill_lots(common.lots(BUSY), 53)), 2)
        self.assertEqual(len(medieval.windmill_lots(common.lots(QUIET), 53)), 2)


if __name__ == "__main__":
    unittest.main()
