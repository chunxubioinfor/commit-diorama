# Changelog

## 1.2.0 — 2026-12-31

- Night mode for the five city themes (`metropolis`, `venice`, `medieval`, `construction`, `tokyo`): `--night` on the command line or `night: true` in the Action also writes `<theme>-night.svg`, for GitHub's dark theme via `<picture>` and `prefers-color-scheme` (README). The buildings' own lights carry the scene: about half the windows lit (each building and floor different, a few switching on and off), lit shopfronts and signs, tower crowns, Tokyo's lanterns and pink blossoms, Venice's lantern gondolas and warm reflections, Medieval's candlelit windows, floodlit building sites and crane beacons; quiet street lamps, a moon and stars, no clouds behind the stats. Island themes stay day-only. Day output is byte-identical to 1.1.0.
- `scripts/gallery.py` renders the README gallery (day for all ten themes, night for the cities, SVG and PNG) from one saved data file.

## 1.1.0 — 2026-12-30

- Optional annotation mode for animation and video tooling: with `COMMIT_DIORAMA_ANNOTATE=1`, buildings, trees, vehicles, landmarks, cranes, windmills, island cells, plants, particles, islets and clouds are wrapped in `<g data-kind="...">` groups with ground anchors, and file compaction is skipped so the groups survive. The detail level is still chosen on the normal output. Off by default: normal output is byte-identical to 1.0.5.

## 1.0.5 — 2026-12-30

- Fix: early in a month, the newest `archipelago` islet's flag floated in the sky behind it (the pole was drawn on row 0 even when the islet starts later in the week). It now stands on the islet's back row.

## 1.0.4 — 2026-12-29

- Fix: `archipelago` crashed when the current week ran into a new month (the padded future days formed an islet of their own). Padding now joins its week's month, so no fake islet appears.

## 1.0.3 — 2026-12-17

- `engine.card()` and `engine.clouds()` take an optional width (and height), so the frame and clouds can be reused for cards of any size. Output for the ten themes is unchanged.

## 1.0.2 — 2026-12-17

- "Most used" no longer lists Jupyter Notebook: GitHub reports notebooks as a language, but they're a file format.

## 1.0.1 — 2026-12-16

- Same picture on every Python version: island averages now use exact float sums (Python 3.12 changed `sum()`), which moved one archipelago prop.
- CI runs in official Python images, so Python 3.9 stays tested.

## 1.0.0 — 2026-12-16

First release.

- Ten animated isometric themes drawn from your contribution calendar:
  - Cities: `metropolis`, `venice`, `medieval`, `construction`, `tokyo`
  - Four-season islands: `floating-island`, `farm`, `lowpoly`, `archipelago`, `voxel`
- Island seasons follow the real calendar day by day, with a `hemisphere: south` option.
- GitHub Action and command-line tool, pure Python standard library, no dependencies.
