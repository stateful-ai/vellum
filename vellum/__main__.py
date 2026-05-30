"""``python -m vellum`` — print a world.

    python -m vellum                 # the world of the day
    python -m vellum oldsalt         # a named seed (shareable — same world for all)
    python -m vellum oldsalt -n 7    # seven nations
    python -m vellum oldsalt --no-color > world.txt
"""
from __future__ import annotations

import argparse
import json
import sys

from .render import render_world
from .world import generate_world, to_dict


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="vellum", description=__doc__)
    p.add_argument("seed", nargs="?", default="the-world-of-the-day",
                   help="any text — the same seed always yields the same world")
    p.add_argument("-n", "--nations", type=int, default=5)
    p.add_argument("--width", type=int, default=40)
    p.add_argument("--height", type=int, default=18)
    p.add_argument("--no-color", action="store_true",
                   help="plain output (also the default when piped)")
    p.add_argument("--json", action="store_true",
                   help="emit the world as JSON instead of the rendered page")
    args = p.parse_args(argv)

    world = generate_world(
        args.seed, n_nations=args.nations, width=args.width, height=args.height,
    )
    if args.json:
        json.dump(to_dict(world), sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
        return 0
    color = not args.no_color and sys.stdout.isatty()
    sys.stdout.write(render_world(world, color=color))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
