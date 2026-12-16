import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

from commit_diorama.__main__ import main
from commit_diorama.data import leveler, summarize

from .helpers import FIXTURE, make_weeks


def run(*args, env=None):
    err, out = io.StringIO(), io.StringIO()
    with mock.patch.dict(os.environ, env or {}, clear=env is not None), \
            contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
        code = main(list(args))
    return code, out.getvalue(), err.getvalue()


class Cli(unittest.TestCase):
    def test_renders_chosen_themes_from_saved_data(self):
        with tempfile.TemporaryDirectory() as out:
            code, stdout, _ = run("someone", "--data", FIXTURE, "--themes", "venice, farm", "--out", out,
                                  "--hemisphere", "south")
            self.assertEqual(code, 0)
            self.assertEqual(sorted(os.listdir(out)), ["farm.svg", "venice.svg"])
            self.assertIn("wrote", stdout)

    def test_save_data_round_trips(self):
        with tempfile.TemporaryDirectory() as out:
            saved = os.path.join(out, "copy.json")
            self.assertEqual(run("x", "--data", FIXTURE, "--themes", "lowpoly", "--out", out, "--save-data", saved)[0], 0)
            self.assertEqual(run("x", "--data", saved, "--themes", "lowpoly", "--out", out)[0], 0)

    def test_unknown_theme(self):
        code, _, err = run("x", "--data", FIXTURE, "--themes", "atlantis")
        self.assertEqual(code, 1)
        self.assertIn("unknown theme atlantis", err)

    def test_missing_token(self):
        code, _, err = run("x", env={})
        self.assertEqual(code, 1)
        self.assertIn("GITHUB_TOKEN", err)

    def test_unreadable_data_file(self):
        code, _, err = run("x", "--data", "/no/such/file.json")
        self.assertEqual(code, 1)
        self.assertIn("cannot read data file", err)

    def test_unknown_user_and_network_errors(self):
        from commit_diorama import data
        with mock.patch.object(data, "api", return_value={"data": {"user": None}, "errors": [
                {"message": "Could not resolve to a User with the login of 'nobody'."}]}):
            code, _, err = run("nobody", env={"GITHUB_TOKEN": "t"})
        self.assertEqual(code, 1)
        self.assertIn("Could not resolve to a User", err)
        with mock.patch.object(data, "api", side_effect=data.DataError("cannot reach GitHub: offline")):
            code, _, err = run("someone", env={"GITHUB_TOKEN": "t"})
        self.assertEqual(code, 1)
        self.assertIn("cannot reach GitHub", err)


class Data(unittest.TestCase):
    def test_levels(self):
        lv = leveler([0, 1, 2, 5, 9, 30])
        self.assertEqual(lv(0), 0)
        self.assertEqual(lv(30), 4)
        self.assertEqual([lv(v) for v in (1, 2, 5, 9, 30)], sorted(lv(v) for v in (1, 2, 5, 9, 30)))
        self.assertEqual(leveler([0, 0])(0), 0)

    def test_summary_and_streak_across_weeks(self):
        weeks = make_weeks(lambda w, d: 1 if (w == 3 and d >= 5) or (w == 4 and d <= 2) else 0)
        info = summarize(weeks, ["Python", "R", "Jupyter Notebook", "TeX", "HTML"])
        self.assertEqual(info["streak"], 5)
        self.assertEqual(info["total"], 5)
        self.assertEqual(len(info["langs"]), 4)

    def test_languages_paginate(self):
        from commit_diorama import data
        pages = {1: [{"fork": False, "language": "R"}] * 100, 2: [{"fork": False, "language": "Python"}] * 3 +
                 [{"fork": True, "language": "Go"}]}
        with mock.patch.object(data, "api", side_effect=lambda path, token: pages[int(path.rsplit("=", 1)[1])]):
            self.assertEqual(data.fetch_languages("u", "t"), ["R", "Python"])


if __name__ == "__main__":
    unittest.main()
