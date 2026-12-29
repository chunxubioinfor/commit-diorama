# Changelog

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
