import contextlib
import datetime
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

    def test_night_writes_city_night_files_only(self):
        with tempfile.TemporaryDirectory() as out:
            code, _, _ = run("someone", "--data", FIXTURE, "--themes", "tokyo,farm", "--night", "--out", out)
            self.assertEqual(code, 0)
            self.assertEqual(sorted(os.listdir(out)), ["farm.svg", "tokyo-night.svg", "tokyo.svg"])
            with open(os.path.join(out, "tokyo.svg")) as day, open(os.path.join(out, "tokyo-night.svg")) as night:
                self.assertNotEqual(day.read(), night.read())

    def test_action_passes_night_only_when_true(self):
        import re
        import subprocess
        action = open(os.path.join(os.path.dirname(__file__), "..", "action.yml")).read()
        self.assertIn("CD_NIGHT: ${{ inputs.night }}", action)
        script = re.search(r"run: \|\n((?:        .*\n?)+)", action).group(1).replace("        ", "", 1)
        script = "\n".join(line[8:] for line in script.splitlines())
        for value, expect in (("true", True), ("false", False), ("", False)):
            env = {"CD_NIGHT": value, "CD_USER": "u", "CD_THEMES": "all", "CD_HEMISPHERE": "north", "CD_OUT": "o",
                   "PATH": os.environ["PATH"]}
            out = subprocess.run(["bash", "-c", "python3() { echo \"$@\"; }\n" + script], env=env,
                                 capture_output=True, text=True, check=True).stdout
            self.assertEqual("--night" in out, expect, value)

    def test_action_passes_year_only_when_set(self):
        import re
        import subprocess
        action = open(os.path.join(os.path.dirname(__file__), "..", "action.yml")).read()
        script = re.search(r"run: \|\n((?:        .*\n?)+)", action).group(1).replace("        ", "", 1)
        script = "\n".join(line[8:] for line in script.splitlines())
        for value, expect in (("2023", True), ("", False)):
            env = {"CD_NIGHT": "false", "CD_USER": "u", "CD_THEMES": "all", "CD_HEMISPHERE": "north", "CD_OUT": "o",
                   "CD_YEAR": value, "PATH": os.environ["PATH"]}
            out = subprocess.run(["bash", "-c", "python3() { echo \"$@\"; }\n" + script], env=env,
                                 capture_output=True, text=True, check=True).stdout
            self.assertEqual("--year" in out, expect, value)
            if expect:
                self.assertIn("2023", out)

    def test_year_draws_a_past_calendar_year(self):
        from commit_diorama import data
        seen = {}

        def fake_api(path, token, query=None, variables=None):
            if path != "/graphql":
                return []
            seen.update(variables)
            return {"data": {"user": {"contributionsCollection": {"contributionCalendar": {"weeks": [
                {"contributionDays": [{"date": "2023-01-02", "weekday": 1, "contributionCount": 3},
                                      {"date": "2023-01-03", "weekday": 2, "contributionCount": 1}]}]}}}}}

        with tempfile.TemporaryDirectory() as out:
            with mock.patch.object(data, "api", side_effect=fake_api):
                code, _, _ = run("someone", "--themes", "farm", "--out", out, "--year", "2023",
                                 env={"GITHUB_TOKEN": "t"})
            self.assertEqual(code, 0)
            self.assertEqual(seen["from"], "2023-01-01T00:00:00Z")
            self.assertEqual(seen["to"], "2023-12-31T23:59:59Z")
            self.assertEqual(sorted(os.listdir(out)), ["farm-2023.svg"])
            with open(os.path.join(out, "farm-2023.svg"), encoding="utf-8") as f:
                self.assertIn("contributions in 2023", f.read())

    def test_year_has_to_be_a_past_year(self):
        code, _, err = run("x", "--data", FIXTURE, "--year", "3000")
        self.assertEqual(code, 1)
        self.assertIn("year must be between", err)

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

    def test_a_year_is_asked_for_in_spans_github_accepts(self):
        from commit_diorama import data
        self.assertEqual(data.spans("2023-01-01T00:00:00Z", "2023-12-31T23:59:59Z"),
                         [("2023-01-01T00:00:00Z", "2023-12-31T23:59:59Z")])
        leap = data.spans("2024-01-01T00:00:00Z", "2024-12-31T23:59:59Z")
        self.assertEqual(len(leap), 2)
        for a, b in leap:
            self.assertLessEqual(datetime.datetime.fromisoformat(b.replace("Z", "+00:00")) -
                                 datetime.datetime.fromisoformat(a.replace("Z", "+00:00")), data.MAX_SPAN)

    def test_days_are_grouped_into_weeks_starting_on_sunday(self):
        from commit_diorama import data
        days = {"2023-01-01": (0, 5, "2023-01-01"), "2023-01-02": (1, 2, "2023-01-02"),
                "2023-01-08": (0, 1, "2023-01-08")}
        weeks = data.weeks_from_days(days)
        self.assertEqual([len(w) for w in weeks], [2, 1])
        self.assertEqual(weeks[0][0][2], "2023-01-01")
        self.assertEqual(weeks[1][0][2], "2023-01-08")


if __name__ == "__main__":
    unittest.main()


class Gallery(unittest.TestCase):
    def test_gallery_writes_day_and_city_night_and_keeps_differing_day_files(self):
        import runpy
        gallery = runpy.run_path(os.path.join(os.path.dirname(__file__), "..", "scripts", "gallery.py"), run_name="gallery")
        with tempfile.TemporaryDirectory() as out:
            with contextlib.redirect_stdout(io.StringIO()):
                gallery["main"]([FIXTURE, "--out", out, "--no-png"])
            names = sorted(os.listdir(out))
            self.assertEqual(len(names), 15)
            self.assertIn("tokyo-night.svg", names)
            self.assertNotIn("farm-night.svg", names)
            with open(os.path.join(out, "farm.svg"), "w") as f:
                f.write("<svg/>")  # stands in for an older gallery image
            log = io.StringIO()
            with contextlib.redirect_stdout(log):
                gallery["main"]([FIXTURE, "--out", out, "--no-png"])
            self.assertIn("farm: differs", log.getvalue())
            self.assertIn("tokyo-night: unchanged", log.getvalue())
            self.assertEqual(open(os.path.join(out, "farm.svg")).read(), "<svg/>")

