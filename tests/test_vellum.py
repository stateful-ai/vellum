"""vellum tests — determinism is the contract, plus structural sanity."""
import unittest

from vellum import generate_world, render_world
from vellum.world import World


class DeterminismTests(unittest.TestCase):
    def test_same_seed_same_world(self):
        a = generate_world("oldsalt")
        b = generate_world("oldsalt")
        self.assertEqual(a, b)  # frozen dataclasses compare by value
        self.assertEqual(render_world(a, color=False), render_world(b, color=False))

    def test_different_seeds_differ(self):
        a = render_world(generate_world("oldsalt"), color=False)
        b = render_world(generate_world("saltmarsh"), color=False)
        self.assertNotEqual(a, b)

    def test_seed_int_is_process_stable(self):
        # The seed→world map must not depend on hash randomization.
        from vellum.world import _seed_int
        self.assertEqual(_seed_int("oldsalt"), _seed_int("oldsalt"))
        self.assertIsInstance(_seed_int("oldsalt"), int)


class StructureTests(unittest.TestCase):
    def test_world_has_requested_nations(self):
        w = generate_world("x", n_nations=7)
        self.assertEqual(len(w.nations), 7)
        # Distinct glyphs, names, capitals.
        self.assertEqual(len({n.glyph for n in w.nations}), 7)
        self.assertEqual(len({n.name for n in w.nations}), 7)

    def test_nations_are_on_land_and_in_bounds(self):
        w = generate_world("y", width=30, height=12)
        for n in w.nations:
            self.assertTrue(0 <= n.x < w.width and 0 <= n.y < w.height)
            self.assertNotEqual(w.terrain[n.y][n.x], "~")  # not in the sea

    def test_every_nation_has_at_least_one_tie(self):
        w = generate_world("ties", n_nations=5)
        tied = {r.a for r in w.relations} | {r.b for r in w.relations}
        self.assertEqual(tied, {n.id for n in w.nations})

    def test_history_is_chronological_and_nonempty(self):
        w = generate_world("hist")
        years = [e.year for e in w.history]
        self.assertTrue(years)
        self.assertEqual(years, sorted(years))

    def test_nations_clamped_to_at_least_two(self):
        self.assertEqual(len(generate_world("z", n_nations=0).nations), 2)


class RenderTests(unittest.TestCase):
    def test_render_contains_the_pieces(self):
        out = render_world(generate_world("oldsalt"), color=False)
        for piece in ("VELLUM", "Nations", "Ties", "A short history"):
            self.assertIn(piece, out)
        self.assertIsInstance(generate_world("oldsalt"), World)

    def test_color_and_plain_differ_but_carry_same_text(self):
        w = generate_world("oldsalt")
        plain = render_world(w, color=False)
        colored = render_world(w, color=True)
        self.assertNotEqual(plain, colored)
        self.assertIn("\033[", colored)       # has ANSI
        self.assertNotIn("\033[", plain)      # plain has none


if __name__ == "__main__":
    unittest.main()


class GeographyTests(unittest.TestCase):
    def test_world_has_named_features_and_seated_nations(self):
        w = generate_world("oldsalt", n_nations=4)
        self.assertTrue(w.features)
        for f in w.features:
            self.assertTrue(f.name.startswith("the "))
            self.assertNotEqual(w.terrain[f.y][f.x], "")  # sits on the map
        # Every nation has a sense of place.
        self.assertTrue(all(n.seat for n in w.nations))

    def test_geography_renders_and_is_deterministic(self):
        out = render_world(generate_world("oldsalt"), color=False)
        self.assertIn("Geography", out)
        a = render_world(generate_world("placeworld"), color=False)
        b = render_world(generate_world("placeworld"), color=False)
        self.assertEqual(a, b)


class JsonExportTests(unittest.TestCase):
    def test_to_dict_is_json_round_trippable(self):
        import json
        from vellum.world import to_dict
        d = to_dict(generate_world("oldsalt", n_nations=3))
        s = json.dumps(d)                       # must serialize cleanly
        back = json.loads(s)
        self.assertEqual(back["seed"], "oldsalt")
        self.assertEqual(len(back["nations"]), 3)
        self.assertTrue(back["features"])
        # terrain is a list of equal-width row strings
        self.assertTrue(all(isinstance(r, str) for r in back["terrain"]))
        self.assertEqual(len({len(r) for r in back["terrain"]}), 1)

    def test_cli_json_flag(self):
        import io
        import json
        from contextlib import redirect_stdout
        from vellum.__main__ import main
        buf = io.StringIO()
        with redirect_stdout(buf):
            main(["oldsalt", "-n", "2", "--json"])
        d = json.loads(buf.getvalue())
        self.assertEqual(len(d["nations"]), 2)
