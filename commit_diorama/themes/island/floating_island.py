"""Floating island: four seasons that blend day by day, real trees, weather, a waterfall."""
import random

from ...engine import card, clouds, H, overlay, W
from .common import (
    bob, build_cells, circ, PAINT, particles, pick_pond, set_hemisphere, setview, slab, SOIL_DEFS,
    waterfall, world)


def cloud_sea(rng, color="#ffffff", opacity=".92", y=H - 4, blur=""):
    puffs = "".join(circ(x, y + rng.uniform(-4, 12), rng.uniform(26, 44), color) for x in range(-30, W + 60, 44))
    return (f'<g opacity="{opacity}"{blur}><animateTransform attributeName="transform" type="translate" values="0 0;-22 0;0 0" '
            f'dur="26s" repeatCount="indefinite"/>{puffs}</g>')


# ---------- refined floating island ----------

def render(weeks, info, hemisphere="north", seed=11):
    set_hemisphere(hemisphere)
    setview()
    rng = random.Random(seed)
    cells = build_cells(weeks)
    pond = pick_pond(cells)
    n = len(weeks)
    land = (slab(n, rng) + world(cells, PAINT) + (waterfall(pond) if pond else "") + particles(cells, rng))
    body = (clouds(rng, 4, (190, 330), 1.1) + bob(land) + cloud_sea(rng) + overlay(info, "#3d8b4f"))
    return card(body, ("#cfe6fa", "#e8f1f9"), SOIL_DEFS)
