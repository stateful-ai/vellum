"""The lexicon — curated word pools the generator draws on.

Everything here is *data*: evocative fragments combined deterministically by
``world.py`` so a seed always yields the same world, but two seeds feel like
different places. Pools are intentionally a little poetic — an atlas should read
like a half-remembered history book, not a spreadsheet.
"""
from __future__ import annotations

# Syllables for procedural place/nation names — soft and hard sets so a name
# can lean lyrical ("Aluvenia") or stark ("Grokmar").
NAME_ONSET = (
    "Al", "Bel", "Cor", "Dra", "El", "Fen", "Gor", "Hal", "Ish", "Kar",
    "Lor", "Mar", "Nor", "Oss", "Pyr", "Quel", "Ros", "Syl", "Tor", "Ul",
    "Vai", "Wyn", "Xan", "Yr", "Zel", "Bra", "Cae", "Dun", "Esh", "Fjor",
)
NAME_MIDDLE = (
    "a", "e", "i", "o", "u", "av", "en", "ir", "ol", "un", "ae", "io",
    "and", "eth", "ist", "orn", "une", "yr", "al", "em",
)
NAME_CODA = (
    "ia", "or", "eth", "mar", "wood", "fell", "gard", "holm", "stead",
    "reach", "vale", "moor", "spire", "ford", "haven", "march", "wick",
    "land", "esh", "an", "ys",
)

# Government forms — each shapes how a nation reads.
GOVERNMENTS = (
    "Confederation", "Republic", "Dominion", "League", "Khanate",
    "Free Cities", "Theocracy", "Hegemony", "Commonwealth", "Principality",
    "Collective", "Sultanate", "Protectorate", "Assembly",
)

# A culture is an adjective + an archetype noun — "mercantile river-folk",
# "ironbound clans". Pools are paired loosely by vibe in world.py.
CULTURE_ADJ = (
    "mercantile", "ironbound", "seafaring", "nomadic", "scholarly",
    "devout", "martial", "pastoral", "artisan", "frontier", "ancient",
    "mountain-dwelling", "river-bound", "star-reading", "horse-borne",
)
CULTURE_NOUN = (
    "river-folk", "clans", "city-states", "guilds", "wanderers", "orders",
    "houses", "tribes", "mariners", "highlanders", "scholars", "smiths",
    "herders", "traders", "stargazers",
)

# Biomes the map paints with, each a glyph + a name.
BIOMES = (
    ("~", "sea"),
    (".", "plains"),
    ('"', "grassland"),
    ("^", "mountains"),
    ("*", "forest"),
    (":", "desert"),
    ("%", "marsh"),
)

# Motto fragments — a nation's words, assembled "By <X>, <Y>".
MOTTO_BY = (
    "blood", "trade", "the tide", "iron", "starlight", "the old roads",
    "stone", "the long memory", "the river", "open hands", "the high passes",
    "salt", "the first law", "wind", "the deep vaults",
)
MOTTO_WE = (
    "we endure", "we prosper", "we remember", "we hold", "we wander far",
    "we are never conquered", "we keep faith", "we rise", "we bind the world",
    "we answer", "we outlast the stone", "we are many", "we do not kneel",
)

# Relation flavors — how two neighbours regard each other.
ALLIANCE_KINDS = (
    "a standing trade pact", "a sworn defensive league", "a royal marriage",
    "an old shared faith", "a river-rights accord", "a grain treaty",
)
RIVALRY_KINDS = (
    "a long border war", "a contested holy site", "a trade embargo",
    "an unpaid blood-debt", "a disputed succession", "a salt monopoly",
)

# History event templates — {a}/{b} are nation names, {year} a year.
FOUNDING_EVENTS = (
    "{year} — {a} is founded where three rivers meet.",
    "{year} — the first stones of {a}'s capital are laid.",
    "{year} — wandering {a} settle the coast and raise a harbor.",
    "{year} — {a} unites the scattered holds under one banner.",
)
WAR_EVENTS = (
    "{year} — {a} and {b} go to war over the border marches.",
    "{year} — {a} sacks a frontier town of {b}; the feud begins.",
    "{year} — the long war between {a} and {b} ends in an uneasy truce.",
)
PACT_EVENTS = (
    "{year} — {a} and {b} sign a pact sealed by trade and marriage.",
    "{year} — {a} opens its roads to {b}'s caravans.",
    "{year} — {a} and {b} found a shared league of free cities.",
)
WONDER_EVENTS = (
    "{year} — {a} completes a great lighthouse seen for leagues.",
    "{year} — {a}'s scholars finish the Library of a Thousand Maps.",
    "{year} — {a} raises a wall said to outlast its makers.",
    "{year} — a golden age dawns in {a}; its coins reach distant shores.",
)

# Geographic features — a biome glyph maps to the *kind* of landmark it forms;
# a feature reads as "the <Name> <Kind>" (e.g. "the Korvath Range"). The seat
# verb describes how a nation sits by it ("on the edge of the Thornwood").
FEATURE_KINDS = {
    "~": ("Sea", "Gulf", "Strait", "Deeps"),
    "^": ("Range", "Peaks", "Spine", "Heights"),
    "*": ("Wood", "Forest", "Wilds", "Greenwood"),
    ":": ("Waste", "Sands", "Desert", "Barrens"),
    "%": ("Fens", "Marsh", "Mire", "Sloughs"),
    '"': ("Downs", "Steppe", "Grasslands", "Reach"),
    ".": ("Plains", "Flats", "Lowlands", "Meadows"),
}
FEATURE_NAMES = (
    "Korvath", "Thornwood", "Sael", "Mirelands", "Drum", "Ashen", "Hollow",
    "Sunder", "Vael", "Old", "Grey", "Whitewater", "Black", "Long", "Dawn",
    "Storm", "Silent", "Amber", "Frost", "Hightower", "Ral", "Sorrow",
)
SEAT_VERBS = (
    "on the edge of", "in the shadow of", "hard by", "astride", "below",
    "at the foot of", "along", "within sight of", "north of", "guarding",
)
