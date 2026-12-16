<div align="center">

# commit-diorama

**Your GitHub contribution calendar, built into a living little world.**

Cities rise from your commits. Islands turn through the real seasons, day by day.<br>
Ten animated isometric themes · one GitHub Action · zero dependencies.

<img src="docs/gallery/floating-island.svg" alt="A floating island whose grass, trees and weather change with the seasons across one year of contributions" width="100%">

</div>

## Gallery

Every lot is one day of your last year. The busier the day, the bigger the building or the taller the tree.
Click any picture to open the animated version.

### Cities

| | |
|:-:|:-:|
| [<img src="docs/gallery/metropolis.png" alt="metropolis theme">](docs/gallery/metropolis.svg)<br>**`metropolis`** · parks, houses, shops and towers by activity; roads with traffic | [<img src="docs/gallery/venice.png" alt="venice theme">](docs/gallery/venice.svg)<br>**`venice`** · palazzi rising from the lagoon; gondolas glide through your quiet days |
| [<img src="docs/gallery/medieval.png" alt="medieval theme">](docs/gallery/medieval.svg)<br>**`medieval`** · half-timbered market town, churches, a castle on your best day; fields and windmills | [<img src="docs/gallery/tokyo.png" alt="tokyo theme">](docs/gallery/tokyo.svg)<br>**`tokyo`** · wooden houses, lantern shops and sign towers; a pagoda on your best day; cherry petals |
| [<img src="docs/gallery/construction.png" alt="construction theme">](docs/gallery/construction.svg)<br>**`construction`** · floors go up one by one; your latest weeks are building sites with swinging cranes | |

### Four-season islands

The ground, trees and weather follow each day's date: snow melts into spring blossom, summer turns gold, leaves fall, snow returns.

| | |
|:-:|:-:|
| [<img src="docs/gallery/floating-island.png" alt="floating-island theme">](docs/gallery/floating-island.svg)<br>**`floating-island`** · forests, a waterfall and a sea of clouds | [<img src="docs/gallery/farm.png" alt="farm theme">](docs/gallery/farm.svg)<br>**`farm`** · crops that follow the seasons, barn, windmill, cows and chickens |
| [<img src="docs/gallery/archipelago.png" alt="archipelago theme">](docs/gallery/archipelago.svg)<br>**`archipelago`** · one islet per month, linked by rope bridges | [<img src="docs/gallery/lowpoly.png" alt="lowpoly theme">](docs/gallery/lowpoly.svg)<br>**`lowpoly`** · faceted terrain on a crystal rock |
| [<img src="docs/gallery/voxel.png" alt="voxel theme">](docs/gallery/voxel.svg)<br>**`voxel`** · a blocky sandbox world with snow caps and October pumpkins | |

## Quick start

1. Open your profile repository (the one named after your username, e.g. `octocat/octocat`).
2. Add [`examples/commit-diorama.yml`](examples/commit-diorama.yml) as `.github/workflows/commit-diorama.yml`.
3. Run it once from **Actions → commit-diorama → Run workflow**. After that it updates every day.
4. Show a theme in your `README.md`:

```md
![My year as a floating island](https://raw.githubusercontent.com/<username>/<username>/diorama/floating-island.svg)
```

That's it. The default `GITHUB_TOKEN` is enough; no secrets to create.

## Options

| Input | Default | What it does |
|---|---|---|
| `themes` | `all` | Comma-separated theme ids, e.g. `floating-island,metropolis` |
| `hemisphere` | `north` | `south` flips the island seasons, so December is summer |
| `username` | repo owner | Whose calendar to draw |
| `output-dir` | `commit-diorama` | Where the SVGs are written (`<theme>.svg`) |
| `token` | `github.token` | Token for the GitHub API |

Want your private contributions counted? Turn on **Settings → Public profile → Include private contributions on my profile**.

## Run it locally

No install needed, just Python 3.9+:

```sh
git clone https://github.com/chunxubioinfor/commit-diorama && cd commit-diorama
GITHUB_TOKEN=$(gh auth token) python3 -m commit_diorama <username> --themes tokyo,farm --out dist
open dist/tokyo.svg
```

Or install the command: `pip install git+https://github.com/chunxubioinfor/commit-diorama`, then `commit-diorama <username>`.

Add `--save-data me.json` once and then `--data me.json` to iterate offline. `commit-diorama --help` lists every flag.

## How it works

- The calendar comes from GitHub's GraphQL API, then each day becomes a lot on an isometric grid.
- Every scene is drawn by hand-written Python into a single SVG: no images, no fonts to download, no JavaScript.
  Motion uses SVG's built-in animation, so it plays right inside a GitHub README.
- The island seasons come from a smooth model of the year (snow cover, leaf colour, blossom, harvest), sampled per day, so neighbouring days blend instead of jumping.
- Randomness is seeded, so the same calendar always produces the same picture.

## Good to know

- The cards are light-coloured and are designed to look good on both GitHub themes; night versions for dark mode are on the roadmap.
- Each file is roughly 200–900 KB. Animations are tested in Chrome; if something looks off in another browser, please open an issue with a screenshot.
- The calendar covers the last 365 days, like your profile.

## Contributing

New themes are very welcome: each one is a single Python file. See [CONTRIBUTING.md](CONTRIBUTING.md) for the house rules (honest data, standard library only, size budgets).

## Credits

Inspired by [Platane/snk](https://github.com/Platane/snk) and [yoshi389111/github-profile-3d-contrib](https://github.com/yoshi389111/github-profile-3d-contrib), and by a childhood of city-builder and sandbox games.
No code from those projects is used.

## License

[MIT](LICENSE) © Chunxu Han
