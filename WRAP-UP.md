# commit-diorama: wrap-up

*2026-12-30 · `main`, tag `v1.1.0-final` · 2026-12-16 → 2026-12-30 · for the maintainer's future self and anyone who wants to add a theme*

## 1. Summary

**Question.** Turn a GitHub contribution calendar into something people enjoy looking at: an animated isometric little world that grows from real activity and lives in a profile README.

**Approach.** A pure-Python (standard library only) renderer that maps each of the last 365 days to a lot on an isometric grid and draws the scene by hand into one SVG, animated with SVG's built-in SMIL animation so it plays inside a GitHub README. Shipped as a command-line tool and a GitHub Action that updates daily.

**Main results.**

| Result | Key number | Produced by | Output |
|---|---|---|---|
| Ten animated themes: five cities, five four-season islands | 200–900 KB per SVG, ≤ 1,500 animations | `python3 -m commit_diorama <user> --themes all` | `dist/<theme>.svg` |
| GitHub Action, used by the author's profile | runs daily with the default token | `uses: chunxubioinfor/commit-diorama@v1` | `<theme>.svg` on a `diorama` branch |
| Deterministic, tested output | 31 tests, sha256 snapshots, Python 3.9 and 3.13 in CI | `python3 -m unittest` | `tests/snapshots.json` |
| Optional annotation mode for animation tools | off by default; normal output byte-identical | `COMMIT_DIORAMA_ANNOTATE=1` | `<g data-kind="…">` groups |

**Status.** Finished at v1.1.0 (public, MIT). Dark-mode night versions are mentioned in the README as roadmap, not started (§5).

## 2. Project structure

```tree
commit-diorama/
├── .github/workflows/
│   ├── ci.yml                 # unit tests in python:3.9 and python:3.13 images
│   └── action-smoke.yml       # runs the Action itself against a real calendar
├── commit_diorama/
│   ├── __main__.py            # the CLI (themes, hemisphere, --data/--save-data for offline work)
│   ├── data.py                # GitHub GraphQL calendar + language summary
│   ├── engine.py              # shared drawing: colours, card frame, clouds, stats overlay, size budget, compaction, annotation tag()
│   └── themes/
│       ├── __init__.py        # theme registry (id → render function)
│       ├── city/              # common.py + metropolis, venice, medieval, construction, tokyo
│       └── island/            # common.py (season model) + floating-island, farm, lowpoly, archipelago, voxel
├── tests/
│   ├── fixtures/demo.json     # a saved calendar: every test runs offline
│   ├── snapshots.json         # sha256 of every theme rendered from demo.json
│   └── update_snapshots.py    # refresh after a deliberate art change
├── docs/gallery/              # README images (SVG + PNG per theme)
├── examples/commit-diorama.yml  # the workflow users copy into their profile repo
├── action.yml                 # composite Action: inputs themes, hemisphere, username, output-dir, token
├── CITATION.cff
└── README.md, CONTRIBUTING.md, CHANGELOG.md, LICENSE
```

## 3. Reproduce and reuse

### Setup

```bash
git clone https://github.com/chunxubioinfor/commit-diorama && cd commit-diorama
python3 -m unittest            # Python 3.9+, no install, no network
```

**Data.** Live calendars come from GitHub's API (`GITHUB_TOKEN=$(gh auth token)`). `tests/fixtures/demo.json` is a saved calendar for offline work.

### Reproduce the key results

| Result | Command | Output | Time |
|---|---|---|---|
| Tests | `python3 -m unittest` | `Ran 31 tests … OK` | ~30 s |
| All ten themes, offline | `python3 -m commit_diorama demo --data tests/fixtures/demo.json --out dist` | 10 SVGs, ~3.4 MB in total | ~20 s |
| Your own calendar | `GITHUB_TOKEN=$(gh auth token) python3 -m commit_diorama <user> --out dist` | 10 SVGs | ~30 s |

The offline render is deterministic: the same data always gives byte-identical files on every Python version (that's what the snapshot test checks).

### Use it on new data or extend it

- **Input.** A GitHub username (live) or a saved data file (`--save-data me.json` once, then `--data me.json`): 53 weeks × 7 days of `(weekday, count, date)` plus a short language summary.
- **New theme.** One file in `themes/city/` or `themes/island/` with `render(weeks, info, hemisphere="north")`, registered in `themes/__init__.py`; then refresh snapshots and add gallery images. House rules (honest data, stdlib only, SMIL not CSS, deterministic, budgets, no trademarks) are in `CONTRIBUTING.md`. Wrap buildings, trees and vehicles with `engine.tag()` so annotation mode covers them.
- **Settings tuned to typical calendars.** The size budget (900 KB, 1,500 animations) is enforced by `engine.fit()`, which lowers detail only for very busy calendars. Activity levels map to building size per theme; very unusual calendars (one huge day, a two-week-old account) are covered by the edge-case tests.
- **What it assumes.** The last 365 days, weeks starting on Sunday, as GitHub reports them. Island seasons follow the date; `hemisphere: south` flips them.
- **Release routine.** Bump the version in `pyproject.toml`, `commit_diorama/__init__.py` and `CITATION.cff`; add a CHANGELOG entry; `python3 -m unittest`; push `main`; tag `vX.Y.Z`; move the `v1` tag (`git tag -fa v1 && git push -f origin v1`) so Action users get it; `gh release create`.

### Known pitfalls

- Python 3.12 changed `sum()` for floats; island averages use `math.fsum` so output stays identical across versions. Use `math.fsum` in new season code too.
- GitHub caches README images by URL: when an image changes but keeps its name, the profile can keep showing the old one for a while. Renaming the file forces a refresh.
- Animations are tested in Chrome. Write `keySplines` numbers with a leading zero (`0.2`), which some browsers require.
- The gallery images in `docs/gallery/` were rendered once from a live calendar; there is no script for them. Re-render with the CLI and capture PNGs by screenshotting the SVG in a browser.

## 4. Lessons learned

- **Taste first, code second.** Several early art directions (scientific, dark, flat) were rejected before the light, detailed, game-like isometric style landed. Showing five concrete variants per idea converged faster than describing them.
- **Snapshot tests made fearless releases possible.** Every fix (1.0.1–1.0.5) and the 1.1.0 feature was proven not to change the art for anyone who didn't need the change.
- **Edge cases came from real calendars.** Both archipelago bugs (a crash and a floating flag) appeared only when the current week crossed into a new month; each fix came with a test that failed before it.
- **Keep optional tooling behind a switch.** Annotation mode was needed for the launch video; keeping it off by default meant it could ship without touching anyone's output.

## 5. Loose ends and open ideas

| Item | Why it matters | Where to start |
|---|---|---|
| Night versions for dark mode | Promised as "on the roadmap" in the README | a `palette` per theme in `engine.py` / each family's `common.py`; GitHub's `<picture>` with `prefers-color-scheme` |
| Browser check beyond Chrome | Only Chrome was verified; issues welcome | open the gallery SVGs in Safari and Firefox |
| A gallery script | Gallery images were made by hand | a small script: CLI render → headless browser screenshot |
| GitHub Marketplace listing | Makes the Action easier to find; it's a manual step in the GitHub web UI | the repo's Releases page → "Publish this Action to the GitHub Marketplace" |
| Launch films and images | Made in a separate local project (Remotion), not public | final films are 4:5 LinkedIn cuts at 30 and 60 fps, plus six Rednote images; the lessons are in the promo-video skill (github.com/chunxubioinfor/promo-video) |

---

*Wrap-up checks passed on 2026-12-30: plan vs. done, progress notes, git, README and docs, reproducibility, archive. Anything left open on purpose is listed in §5.*
