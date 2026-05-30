"""vellum — conjure a deterministic fictional world from a seed.

    from vellum import generate_world, render_world
    print(render_world(generate_world("oldsalt")))
"""
from .render import render_world
from .world import World, generate_world

__version__ = "0.1.0"
__all__ = ["World", "generate_world", "render_world", "__version__"]
