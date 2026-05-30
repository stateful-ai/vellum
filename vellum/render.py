"""Render a :class:`~vellum.world.World` to a gorgeous terminal page.

An atlas should be a pleasure to *look* at — a framed map with the nations
marked, a legend of who they are, the ties between them, and a short history.
Colour is optional (``--no-color`` / non-TTY falls back to clean monochrome) so
the output is just as readable piped to a file.
"""
from __future__ import annotations

from .world import World

# --- ANSI palette (kept tiny + local; no dependency) -----------------------
_RESET = "\033[0m"
_BOLD = "\033[1m"
_DIM = "\033[2m"


def _c(code: str, s: str, color: bool) -> str:
    return f"\033[{code}m{s}{_RESET}" if color else s


# Biome glyph → 256-colour code (sea blue, mountains grey, forest green, …).
_BIOME_FG = {
    "~": "38;5;39",   # sea
    ".": "38;5;180",  # plains
    '"': "38;5;107",  # grassland
    "^": "38;5;245",  # mountains
    "*": "38;5;71",   # forest
    ":": "38;5;179",  # desert
    "%": "38;5;108",  # marsh
}
# A rotating palette for the nation glyphs so each reads distinctly on the map.
_NATION_FG = (
    "38;5;203", "38;5;45", "38;5;220", "38;5;213", "38;5;156",
    "38;5;208", "38;5;111", "38;5;229", "38;5;183", "38;5;48",
)


def _render_map(world: World, color: bool) -> str:
    # Overlay each nation's glyph onto its capital cell.
    grid = [list(row) for row in world.terrain]
    glyph_color: dict[tuple[int, int], str] = {}
    for nat in world.nations:
        grid[nat.y][nat.x] = nat.glyph
        glyph_color[(nat.x, nat.y)] = _NATION_FG[nat.id % len(_NATION_FG)]

    lines = []
    top = "╭" + "─" * world.width + "╮"
    lines.append(_c(_DIM[2:-1] if False else "2", top, color))
    for y, row in enumerate(grid):
        cells = []
        for x, g in enumerate(row):
            if (x, y) in glyph_color:
                cells.append(_c(f"1;{glyph_color[(x, y)]}", g, color))
            elif g in _BIOME_FG:
                cells.append(_c(_BIOME_FG[g], g, color))
            else:
                cells.append(g)
        lines.append(_c("2", "│", color) + "".join(cells) + _c("2", "│", color))
    lines.append(_c("2", "╰" + "─" * world.width + "╯", color))
    return "\n".join(lines)


def _render_legend(world: World, color: bool) -> str:
    lines = [_c("1", "Nations", color)]
    for nat in world.nations:
        gc = _NATION_FG[nat.id % len(_NATION_FG)]
        head = _c(f"1;{gc}", f"{nat.glyph}  {nat.name}", color)
        lines.append(f"  {head} — {_c('2', nat.full_name, color)}")
        seat = f", {nat.seat}" if nat.seat else ""
        lines.append(f"       {nat.culture}; capital {_c('1', nat.capital, color)}"
                     f"{_c('2', seat, color)}")
        lines.append(f"       {_c('3', '“' + nat.motto + '”', color)}")
    return "\n".join(lines)


def _render_geography(world: World, color: bool) -> str:
    if not world.features:
        return ""
    lines = [_c("1", "Geography", color)]
    for f in world.features:
        lines.append(f"  {_c('2', '◇', color)} {f.name}")
    return "\n".join(lines)


def _render_relations(world: World, color: bool) -> str:
    if not world.relations:
        return ""
    lines = [_c("1", "Ties", color)]
    for rel in world.relations:
        a, b = world.nation(rel.a).name, world.nation(rel.b).name
        mark = _c("38;5;48", "🤝", color) if rel.friendly else _c("38;5;203", "⚔ ", color)
        lines.append(f"  {mark} {a} ↔ {b}: {rel.kind}")
    return "\n".join(lines)


def _render_history(world: World, color: bool) -> str:
    lines = [_c("1", "A short history", color)]
    for ev in world.history:
        year = ev.year
        label = f"{abs(year)} {'BE' if year < 0 else 'AE'}"  # before/after epoch
        body = ev.text.split("—", 1)[-1].strip()
        lines.append(f"  {_c('2', label.rjust(7), color)}  {body}")
    return "\n".join(lines)


def render_world(world: World, *, color: bool = True) -> str:
    title = _c("1", f"⊹ VELLUM — a world from seed “{world.seed}”", color)
    sub = _c("2", f"{len(world.nations)} nations · {world.width}×{world.height}", color)
    blocks = [
        f"{title}\n{sub}",
        _render_map(world, color),
        _render_geography(world, color),
        _render_legend(world, color),
        _render_relations(world, color),
        _render_history(world, color),
    ]
    return "\n\n".join(b for b in blocks if b) + "\n"
