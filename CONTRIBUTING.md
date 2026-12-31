# Contributing

Thanks for helping build more little worlds! Bug reports, theme ideas and pull requests are all welcome.

## Set up

```sh
git clone https://github.com/chunxubioinfor/commit-diorama
cd commit-diorama
python3 -m unittest                      # no network, no dependencies
python3 -m commit_diorama YOUR_USER --data tests/fixtures/demo.json --out dist   # offline render
```

To render your own calendar you need a token: `GITHUB_TOKEN=$(gh auth token) python3 -m commit_diorama YOUR_USER`.
Add `--save-data me.json` once, then iterate offline with `--data me.json`.

## Snapshot tests

`tests/snapshots.json` holds a hash of every theme rendered from `tests/fixtures/demo.json`.
If you change how a theme looks on purpose, refresh them with `python3 -m tests.update_snapshots`
and say in your pull request which themes changed and why. An unexpected snapshot failure means
your change touched a theme you didn't mean to.

## Adding a theme

1. Create a module in `commit_diorama/themes/city/` or `commit_diorama/themes/island/`
   (or a new family folder) with a `render(weeks, info, hemisphere="north")` function that returns an SVG string.
   Reuse the helpers in the family's `common.py` and in `commit_diorama/engine.py`.
2. Register it in `commit_diorama/themes/__init__.py` with a short, lowercase, hyphenated id.
3. Add it to the snapshot file and the README gallery (`docs/gallery/<id>.svg` + `.png`).

### House rules for themes

- **Honest data**: one lot per calendar day, in calendar order; busier days must read as "more".
- **Standard library only**, and SMIL animation (`<animate>`, `<animateTransform>`, `<animateMotion>`), not CSS animation.
  Write `keySplines` numbers with a leading zero (`0.2`, not `.2`) — some browsers reject the short form.
- **Visible without animation**: the base attributes must show the finished scene; animations only play into it.
- **Deterministic**: seed every random choice, so the same data always gives the same file.
- **Budgets**: under 900 KB and about 1,500 animated elements per file.
- **Leave the stats corner clear**: nothing may fly or drift over the numbers in the top right.
- **No trademarks** in theme names, code or SVG text. "Inspired by city-builder games" is fine; game titles are not.

## Night mode (city themes)

City themes take `mode="night"` and pass `look=night.look(mode, panes=..., neon=..., soft=...)` to `card()`; `None` (the day) leaves the output untouched. The night relights the finished day drawing, so a new city theme only has to say which of its colours are lights:

- `panes`: window glass colour → role. `front`/`right` panes are lit or dark per building and floor; `shop`, `paper`, `cool` and `crown` are always lit; `reflect` turns a translucent reflection on water warm. `night.window_panes(glasses, shops)` covers glass drawn with `glaze()`.
- `neon`: sign colours that stay bright. `soft`: colours that should only dim a little (Tokyo's blossom).
- Lamp heads, car shadows, beacons, lanterns, gondolas, crane tops and site nets are found by shape in `night.py`; reuse those shapes to get their lights for free.

Check the theme with `python3 scripts/gallery.py` (day and night side by side) and keep the night file within the same budgets.

## Annotation mode

`COMMIT_DIORAMA_ANNOTATE=1` wraps meaningful artwork in `<g data-kind="...">` groups so animation tools (such as the launch video) can move buildings one by one. In a new theme, wrap each building, tree or vehicle with `engine.tag(svg, kind, **anchors)`; it returns the SVG unchanged when the mode is off, so snapshots don't move.

## Pull requests

Keep them focused, include a screenshot or the rendered SVG, and make sure `python3 -m unittest` passes.
