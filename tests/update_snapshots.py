"""Refresh tests/snapshots.json after a deliberate visual change: python -m tests.update_snapshots"""
import hashlib
import json

from commit_diorama import THEMES

from .helpers import SNAPSHOTS, demo


def hashes():
    weeks, info = demo()
    return {theme: hashlib.sha256(render(weeks, info).encode("utf-8")).hexdigest() for theme, render in THEMES.items()}


if __name__ == "__main__":
    with open(SNAPSHOTS, "w", encoding="utf-8") as f:
        json.dump(hashes(), f, indent=2)
        f.write("\n")
    print("updated", SNAPSHOTS)
