"""Command line: python -m commit_diorama USER [--themes ...] [--hemisphere ...] [--night] [--out DIR]"""
import argparse
import datetime
import os
import sys

from . import __version__, data
from .themes import NIGHT_THEMES, THEMES


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="commit-diorama",
        description="Render a GitHub contribution calendar as animated isometric dioramas (one SVG per theme).")
    p.add_argument("user", help="GitHub username")
    p.add_argument("--themes", default="all",
                   help="comma-separated theme ids, or 'all' (default). Themes: " + ", ".join(THEMES))
    p.add_argument("--hemisphere", choices=("north", "south"), default="north",
                   help="which half of the year is summer in the island themes (default: north)")
    p.add_argument("--night", action="store_true",
                   help="also write <theme>-night.svg, a night version for dark mode, for the city themes ("
                        + ", ".join(NIGHT_THEMES) + "); island themes have no night version and ignore this")
    p.add_argument("--year", type=int, metavar="YYYY",
                   help="draw one past calendar year (e.g. 2023) instead of the last 365 days; the files are "
                        "named <theme>-YYYY.svg")
    p.add_argument("--out", default="dist", help="output directory (default: dist)")
    p.add_argument("--data", metavar="FILE", help="render from a saved data file instead of calling GitHub")
    p.add_argument("--save-data", metavar="FILE", help="also write the data to FILE, for offline renders later")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    a = p.parse_args(argv)
    this_year = datetime.date.today().year
    if a.year is not None and not 2008 <= a.year <= this_year:
        return fail(f"year must be between 2008 and {this_year}")

    themes = list(THEMES) if a.themes.strip() == "all" else [t.strip() for t in a.themes.split(",") if t.strip()]
    unknown = [t for t in themes if t not in THEMES]
    if unknown or not themes:
        return fail(f"unknown theme {', '.join(unknown) or '(none given)'}; choose from: {', '.join(THEMES)}")
    try:
        if a.data:
            weeks, info = data.load(a.data)
        else:
            token = os.environ.get("GITHUB_TOKEN")
            if not token:
                return fail("set GITHUB_TOKEN to a GitHub token, or pass --data FILE")
            weeks, info = data.fetch(a.user, token, a.year)
    except data.DataError as e:
        return fail(str(e))
    if a.year:
        info = {**info, "label": f"contributions in {a.year}"}
    if a.save_data:
        data.save(a.save_data, weeks, info)

    os.makedirs(a.out, exist_ok=True)
    suffix = f"-{a.year}" if a.year else ""
    for theme in themes:
        for mode in ("day", "night") if a.night and theme in NIGHT_THEMES else ("day",):
            path = os.path.join(a.out, f"{theme}{suffix}.svg" if mode == "day" else f"{theme}{suffix}-night.svg")
            with open(path, "w", encoding="utf-8") as f:
                f.write(THEMES[theme](weeks, info, a.hemisphere, mode=mode) if mode == "night" else
                        THEMES[theme](weeks, info, a.hemisphere))
            print("wrote", path)
    return 0


def fail(message):
    print(f"commit-diorama: error: {message}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
