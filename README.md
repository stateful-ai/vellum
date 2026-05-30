# atlas

> Type a word. Get a world.

**atlas** conjures a coherent fictional world from any seed — a framed map, a
handful of named nations (each with a culture, a capital, and words of their
own), the alliances and feuds between them, and a short history that ties it all
together. It's fully **deterministic**: a seed is an address, and anyone who
types the same word sees the same world you did.

No dependencies, no network, no cost. Just the Python standard library and a
little poetry.

```
$ python -m vellum oldsalt

⊹ VELLUM — a world from seed “oldsalt”
5 nations · 40×18

╭────────────────────────────────────────╮
│~~~~*~*~~~~~~~~~~~~~~~~~**~~~~~~~~~^~~~~ │
│~^^*********%%%%%E%""****%^^^^^***^^^^~~ │
│~^^***B*****%%%%%%"""****%^^^^^*******~~ │
│  …  (seas ~  plains .  grass "  peaks ^  forest *  desert :  marsh %)  │
╰────────────────────────────────────────╯

Nations
  A  Roshaven — the Sultanate of Roshaven
       river-bound traders; capital Toria
       “By starlight, we hold.”
  C  Xangard — the Khanate of Xangard
       frontier stargazers; capital Ishesh
       “By iron, we outlast the stone.”
  …

Ties
  ⚔  Roshaven ↔ Quelspire: an unpaid blood-debt
  🤝 Roshaven ↔ Alys: a river-rights accord

A short history
   852 BE  the first stones of Roshaven's capital are laid.
   583 BE  Roshaven sacks a frontier town of Quelspire; the feud begins.
   180 BE  Quelspire completes a great lighthouse seen for leagues.
```

## Use it

```bash
python -m vellum                 # the world of the day
python -m vellum oldsalt         # a named seed — shareable, same world for everyone
python -m vellum oldsalt -n 7    # seven nations
python -m vellum oldsalt --no-color > world.txt   # plain text (also the default when piped)
python -m vellum oldsalt --json > world.json      # the whole world as data — share it, diff it, build on it
```

Or as a library:

```python
from vellum import generate_world, render_world

world = generate_world("oldsalt", n_nations=6)
print(render_world(world))

for nation in world.nations:
    print(nation.full_name, "—", nation.motto)
```

## How it works

A seed becomes a single seeded RNG; everything downstream is a pure function of
it, so worlds are reproducible byte-for-byte on any machine.

- **`vellum/lexicon.py`** — the curated word pools (name fragments, governments,
  cultures, mottos, history templates). The *data* an atlas is made of.
- **`vellum/world.py`** — the generator. Voronoi-ish terrain, capitals spread
  across the land, neighbourly alliances and feuds, and a chronological history.
- **`vellum/render.py`** — the gorgeous terminal page (optional 256-colour;
  clean monochrome when piped).

Every world is a small, self-consistent story. Go find a good seed.

## Develop

```bash
python -m pytest -q     # determinism is the contract
ruff check .
```

Part of the **stateful-ai** side-project galaxy — local-first, $0, built for the
joy of it.
