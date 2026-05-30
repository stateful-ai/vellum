"""The generator — a seed becomes a coherent world.

Everything is a pure function of the seed: ``generate_world(seed)`` always yields
the same world, byte for byte, on any machine (one ``random.Random(seed)``, no
clock, no global state). That determinism is the point — a seed is an *address*
you can share, and a friend who types it sees the same world you did.
"""
from __future__ import annotations

import random
from dataclasses import asdict, dataclass

from . import lexicon

# Nation map glyphs — capital letters, so a nation reads as "A" on the map and
# "A — Aluvenia" in the legend. Caps the world at 26 nations (plenty).
_GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


@dataclass(frozen=True)
class Feature:
    name: str        # full landmark name, e.g. "the Korvath Range"
    kind: str        # Range / Wood / Sea / …
    glyph: str       # the biome glyph it sits on
    x: int
    y: int


@dataclass(frozen=True)
class Nation:
    id: int
    glyph: str
    name: str
    government: str
    culture: str
    capital: str
    motto: str
    x: int
    y: int
    seat: str = ""   # "on the edge of the Thornwood" — its place in the world

    @property
    def full_name(self) -> str:
        return f"the {self.government} of {self.name}"


@dataclass(frozen=True)
class Relation:
    a: int           # nation id
    b: int           # nation id
    friendly: bool
    kind: str        # flavor text


@dataclass(frozen=True)
class Event:
    year: int
    text: str


@dataclass(frozen=True)
class World:
    seed: str
    width: int
    height: int
    terrain: tuple[tuple[str, ...], ...]   # rows of biome glyphs
    features: tuple[Feature, ...]
    nations: tuple[Nation, ...]
    relations: tuple[Relation, ...]
    history: tuple[Event, ...]

    def nation(self, nid: int) -> Nation:
        return self.nations[nid]


def _seed_int(seed: str) -> int:
    # Stable across processes (no hash randomization), unlike builtin hash().
    h = 1469598103934665603
    for ch in str(seed).encode("utf-8"):
        h = ((h ^ ch) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return h


def _make_name(rng: random.Random) -> str:
    name = rng.choice(lexicon.NAME_ONSET)
    if rng.random() < 0.55:
        name += rng.choice(lexicon.NAME_MIDDLE)
    name += rng.choice(lexicon.NAME_CODA)
    return name.capitalize()


def _make_terrain(rng: random.Random, width: int, height: int
                  ) -> tuple[tuple[str, ...], ...]:
    """Voronoi-ish regions: scatter biome seeds, each cell takes the nearest
    seed's biome — coherent continents/seas instead of static."""
    n_seeds = max(6, (width * height) // 14)
    seeds = []
    for _ in range(n_seeds):
        sx, sy = rng.randrange(width), rng.randrange(height)
        # Bias the edges toward sea so the map reads as land surrounded by water.
        glyph = rng.choice(lexicon.BIOMES)[0]
        seeds.append((sx, sy, glyph))
    rows = []
    for y in range(height):
        row = []
        for x in range(width):
            edge = min(x, y, width - 1 - x, height - 1 - y)
            if edge == 0 and rng.random() < 0.8:
                row.append("~")  # a watery rim
                continue
            best = min(seeds, key=lambda s: (s[0] - x) ** 2 + (s[1] - y) ** 2)
            row.append(best[2])
        rows.append(tuple(row))
    return tuple(rows)


def _land_cells(terrain: tuple[tuple[str, ...], ...]) -> list[tuple[int, int]]:
    return [
        (x, y)
        for y, row in enumerate(terrain)
        for x, g in enumerate(row)
        if g != "~"
    ]


def _make_features(rng: random.Random, terrain, count: int) -> tuple[Feature, ...]:
    """Name a handful of distinctive landmarks (a range, a wood, a sea…),
    spread across the map — the world's sense of place."""
    cells = [
        (x, y, g)
        for y, row in enumerate(terrain)
        for x, g in enumerate(row)
        if g in lexicon.FEATURE_KINDS
    ]
    rng.shuffle(cells)
    names = list(lexicon.FEATURE_NAMES)
    rng.shuffle(names)
    features: list[Feature] = []
    chosen: list[tuple[int, int]] = []
    for x, y, g in cells:
        if not names or len(features) >= count:
            break
        if all((x - c[0]) ** 2 + (y - c[1]) ** 2 >= 25 for c in chosen):
            kind = rng.choice(lexicon.FEATURE_KINDS[g])
            features.append(Feature(
                name=f"the {names.pop()} {kind}", kind=kind, glyph=g, x=x, y=y))
            chosen.append((x, y))
    return tuple(features)


def _seat_for(rng: random.Random, x: int, y: int,
              features: tuple[Feature, ...]) -> str:
    if not features:
        return ""
    near = min(features, key=lambda f: (f.x - x) ** 2 + (f.y - y) ** 2)
    return f"{rng.choice(lexicon.SEAT_VERBS)} {near.name}"


def _make_nations(rng: random.Random, terrain, features: tuple[Feature, ...],
                  n: int) -> tuple[Nation, ...]:
    land = _land_cells(terrain)
    rng.shuffle(land)
    # Spread capitals: greedily take cells far from already-chosen ones.
    chosen: list[tuple[int, int]] = []
    for cell in land:
        if all((cell[0] - c[0]) ** 2 + (cell[1] - c[1]) ** 2 >= 9 for c in chosen):
            chosen.append(cell)
        if len(chosen) == n:
            break
    while len(chosen) < n and land:          # fallback if the map is tight
        chosen.append(land[len(chosen) % len(land)])

    nations = []
    for i, (x, y) in enumerate(chosen[:n]):
        name = _make_name(rng)
        gov = rng.choice(lexicon.GOVERNMENTS)
        culture = f"{rng.choice(lexicon.CULTURE_ADJ)} {rng.choice(lexicon.CULTURE_NOUN)}"
        capital = _make_name(rng)
        motto = (f"By {rng.choice(lexicon.MOTTO_BY)}, "
                 f"{rng.choice(lexicon.MOTTO_WE)}.")
        nations.append(Nation(
            id=i, glyph=_GLYPHS[i], name=name, government=gov, culture=culture,
            capital=capital, motto=motto, x=x, y=y,
            seat=_seat_for(rng, x, y, features),
        ))
    return tuple(nations)


def _make_relations(rng: random.Random, nations: tuple[Nation, ...]
                    ) -> tuple[Relation, ...]:
    """Near neighbours regard each other — some ally, some feud. Each nation
    gets at least one tie so no one is an island."""
    rels: list[Relation] = []
    seen: set[tuple[int, int]] = set()
    for a in nations:
        others = sorted(
            (b for b in nations if b.id != a.id),
            key=lambda b: (b.x - a.x) ** 2 + (b.y - a.y) ** 2,
        )
        for b in others[:2]:                  # two nearest neighbours
            key = (min(a.id, b.id), max(a.id, b.id))
            if key in seen:
                continue
            seen.add(key)
            friendly = rng.random() < 0.5
            kind = rng.choice(
                lexicon.ALLIANCE_KINDS if friendly else lexicon.RIVALRY_KINDS
            )
            rels.append(Relation(a=key[0], b=key[1], friendly=friendly, kind=kind))
    return tuple(rels)


def _make_history(rng: random.Random, nations, relations) -> tuple[Event, ...]:
    events: list[Event] = []
    year = rng.randint(-900, -600)
    # Foundings, in chronological order.
    for nat in nations:
        year += rng.randint(15, 70)
        tmpl = rng.choice(lexicon.FOUNDING_EVENTS)
        events.append(Event(year, tmpl.format(year=year, a=nat.name)))
    # Wars / pacts from the relations.
    for rel in relations:
        year += rng.randint(10, 90)
        pool = lexicon.PACT_EVENTS if rel.friendly else lexicon.WAR_EVENTS
        tmpl = rng.choice(pool)
        events.append(Event(year, tmpl.format(
            year=year, a=nations[rel.a].name, b=nations[rel.b].name)))
    # A few wonders/golden ages to close on a high note.
    for _ in range(max(1, len(nations) // 2)):
        year += rng.randint(20, 80)
        nat = rng.choice(nations)
        tmpl = rng.choice(lexicon.WONDER_EVENTS)
        events.append(Event(year, tmpl.format(year=year, a=nat.name)))
    events.sort(key=lambda e: e.year)
    return tuple(events)


def to_dict(world: World) -> dict:
    """The world as plain JSON-serializable data — a seed is an address, so the
    world it resolves to should be portable (share it, diff it, build on it).
    ``terrain`` is flattened to a list of row strings for compactness."""
    data = asdict(world)
    data["terrain"] = ["".join(row) for row in world.terrain]
    return data


def generate_world(seed: str, *, n_nations: int = 5,
                   width: int = 40, height: int = 18) -> World:
    """Conjure a deterministic world from ``seed``. Same seed → same world."""
    n_nations = max(2, min(n_nations, len(_GLYPHS)))
    rng = random.Random(_seed_int(seed))
    terrain = _make_terrain(rng, width, height)
    features = _make_features(rng, terrain, count=max(3, n_nations))
    nations = _make_nations(rng, terrain, features, n_nations)
    relations = _make_relations(rng, nations)
    history = _make_history(rng, nations, relations)
    return World(
        seed=str(seed), width=width, height=height, terrain=terrain,
        features=features, nations=nations, relations=relations, history=history,
    )
