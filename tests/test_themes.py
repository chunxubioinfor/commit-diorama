import json
import os
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

from commit_diorama import THEMES
from commit_diorama.data import summarize
from commit_diorama.engine import BUDGET_ANIMATIONS, BUDGET_BYTES

from .helpers import SNAPSHOTS, demo, edge_cases
from .update_snapshots import hashes

ISLANDS = ["floating-island", "farm", "lowpoly", "archipelago", "voxel"]


def expected():
    with open(SNAPSHOTS, encoding="utf-8") as f:
        return json.load(f)


class Snapshots(unittest.TestCase):
    def test_demo_output_unchanged(self):
        """A failure here means the art changed. If that was deliberate: python -m tests.update_snapshots"""
        self.assertEqual(hashes(), expected())

    def test_demo_within_budget(self):
        weeks, info = demo()
        for theme, render in THEMES.items():
            svg = render(weeks, info)
            self.assertLess(len(svg), BUDGET_BYTES, theme)
            self.assertLessEqual(svg.count("<animate"), BUDGET_ANIMATIONS, theme)


class EdgeCases(unittest.TestCase):
    def test_every_theme_renders_valid_svg(self):
        for name, weeks in edge_cases().items():
            info = summarize(weeks, ["Python", "R"])
            for theme, render in THEMES.items():
                for hemisphere in ("north", "south"):
                    with self.subTest(data=name, theme=theme, hemisphere=hemisphere):
                        svg = render(weeks, info, hemisphere)
                        ET.fromstring(svg)
                        self.assertLess(len(svg), BUDGET_BYTES)
                        self.assertLessEqual(svg.count("<animate"), BUDGET_ANIMATIONS)


class Annotate(unittest.TestCase):
    def test_annotate_groups_artwork_and_leaves_normal_output_alone(self):
        weeks, info = demo()
        with mock.patch.dict(os.environ, {"COMMIT_DIORAMA_ANNOTATE": "1"}):
            for theme, render in THEMES.items():
                with self.subTest(theme=theme):
                    svg = render(weeks, info)
                    ET.fromstring(svg)
                    self.assertIn('data-kind="', svg)
        self.assertEqual(hashes(), expected())


class Night(unittest.TestCase):
    def test_night_looks_render_within_budget_and_leave_day_alone(self):
        weeks, info = demo()
        for theme in ("metropolis", "tokyo"):
            day = THEMES[theme](weeks, info)
            for mode in ("night",):
                with self.subTest(theme=theme, mode=mode):
                    svg = THEMES[theme](weeks, info, mode=mode)
                    ET.fromstring(svg)
                    self.assertNotEqual(svg, day)
                    self.assertLess(len(svg), BUDGET_BYTES)
                    self.assertLessEqual(svg.count("<animate"), BUDGET_ANIMATIONS)
        self.assertEqual(hashes(), expected())

class Hemisphere(unittest.TestCase):
    def test_south_changes_islands_only(self):
        weeks, info = demo()
        for theme, render in THEMES.items():
            same = render(weeks, info, "north") == render(weeks, info, "south")
            self.assertEqual(same, theme not in ISLANDS, theme)

    def test_north_after_south_is_unchanged(self):
        weeks, info = demo()
        for theme in ISLANDS:
            THEMES[theme](weeks, info, "south")
        self.assertEqual(hashes(), expected())

    def test_bad_hemisphere_is_rejected(self):
        weeks, info = demo()
        with self.assertRaises(ValueError):
            THEMES["farm"](weeks, info, "east")


if __name__ == "__main__":
    unittest.main()


class Languages(unittest.TestCase):
    def test_notebooks_are_not_listed_as_a_language(self):
        weeks, info = demo()
        info = dict(info, langs=["Jupyter Notebook", "Python", "R"])
        svg = THEMES["metropolis"](weeks, info)
        self.assertNotIn("Jupyter", svg)
        self.assertIn(">Python<", svg)
