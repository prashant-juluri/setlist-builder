"""Offline tests for the Setlist Builder scripts. No network or Spotify account needed.

Run from the repo root:  python -m unittest discover -s tests
"""
import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "setlist-builder", "scripts")
EXAMPLES = os.path.join(ROOT, "skills", "setlist-builder", "examples")
sys.path.insert(0, SCRIPTS)

import build_spotify_playlist as build  # noqa: E402
import export_playlist as export  # noqa: E402


def track(name, artist, uri=None, ms=300000):
    return {"name": name, "artists": [{"name": a} for a in artist.split(", ")],
            "uri": uri or f"spotify:track:{abs(hash((name, artist))) % 10**8}", "duration_ms": ms, "type": "track"}


class FakeSpotify:
    """Stands in for spotipy.Spotify. Every track 'exists' except titles containing NOPE."""

    def __init__(self):
        self.created, self.added = None, []

    def search(self, q, type="track", limit=10, market=None):
        assert limit <= 10
        if "NOPE" in q:
            return {"tracks": {"items": []}}
        if q.startswith('artist:"'):
            a = q.split('"')[1]
            items = [track(f"{a} Hit {i}", a) for i in range(5)] + [track("Collab", "Someone Else")]
        elif q.startswith('track:"'):
            t, a = q.split('"')[1], q.split('"')[3]
            items = [track(t, a)]
        else:
            items = []
        return {"tracks": {"items": items}}

    def current_user_playlist_create(self, name, public=True, description=""):
        self.created = {"name": name, "public": public}
        return {"id": "pl1", "external_urls": {"spotify": "https://open.spotify.com/playlist/pl1"}}

    def playlist_add_items(self, pid, uris):
        self.added.extend(uris)

    def playlist(self, pid, fields=None):
        return {"name": "Test Playlist"}

    def playlist_items(self, pid, additional_types=None):
        return {"items": [{"track": track("Frog Pond", "Abakus", ms=431000)},
                          {"track": track("Sada", "Tech Panda, Kenzani", ms=286000)}], "next": None}

    def next(self, res):
        return None


def run(module, argv, fake):
    out = io.StringIO()
    with mock.patch.object(module, "get_client", return_value=fake), \
         mock.patch.object(sys, "argv", [module.__name__] + argv), redirect_stdout(out):
        module.main()
    return out.getvalue()


class ParseTests(unittest.TestCase):
    def test_lines(self):
        p = build.parse_line
        self.assertEqual(p("Solar - Album Rework - Abakus"), ("Solar - Album Rework", "Abakus"))
        self.assertEqual(p("Sada - Tech Panda, Kenzani  # NEW 125 BPM"), ("Sada", "Tech Panda, Kenzani"))
        self.assertEqual(p("artist: Suduaya   # NEW"), (None, "Suduaya"))
        self.assertEqual(p("12. ★ Cirrus – Bonobo"), ("Cirrus", "Bonobo"))
        self.assertIsNone(p("# --- Opening ---"))
        self.assertIsNone(p("   "))

    def test_examples_parse(self):
        for f in os.listdir(EXAMPLES):
            with open(os.path.join(EXAMPLES, f), encoding="utf-8") as fh:
                rows = [r for r in (build.parse_line(l) for l in fh) if r]
            self.assertTrue(rows, f)
            for title, artist in rows:
                self.assertTrue(artist, f"{f}: missing artist for {title!r}")

    def test_playlist_id(self):
        self.assertEqual(export.playlist_id("https://open.spotify.com/playlist/0lLMffI8AmoeW1AS881XEy?si=x"),
                         "0lLMffI8AmoeW1AS881XEy")


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.join(os.path.dirname(__file__), "_set.txt")
        with open(self.tmp, "w", encoding="utf-8") as f:
            f.write("# --- Opening ---\nFrog Pond - Abakus\nartist: Suduaya\nNOPE Track - Nobody\n")

    def tearDown(self):
        os.remove(self.tmp)

    def test_dry_run_creates_nothing(self):
        fake = FakeSpotify()
        out = run(build, [self.tmp, "--name", "T", "--dry-run"], fake)
        self.assertIsNone(fake.created)
        self.assertIn("MISSING NOPE Track - Nobody", out)
        self.assertIn("Dry run", out)

    def test_create(self):
        fake = FakeSpotify()
        run(build, [self.tmp, "--name", "T", "--per-artist", "3"], fake)
        self.assertEqual(fake.created, {"name": "T", "public": False})
        self.assertEqual(len(fake.added), 4)  # 1 track + 3 artist tracks, no collab, no missing

    def test_all_examples_dry_run(self):
        for f in os.listdir(EXAMPLES):
            out = run(build, [os.path.join(EXAMPLES, f), "--name", "T", "--dry-run"], FakeSpotify())
            self.assertNotIn("MISSING", out, f)


class ExportTests(unittest.TestCase):
    def test_export(self):
        out = run(export, ["0lLMffI8AmoeW1AS881XEy"], FakeSpotify())
        self.assertIn("Frog Pond - Abakus  # 7:11", out)
        self.assertIn("Sada - Tech Panda, Kenzani  # 4:46", out)
        self.assertIn("# total runtime 0h 11m", out)


class AuthTests(unittest.TestCase):
    def test_no_client_id_exits_cleanly(self):
        import spotify_auth
        with mock.patch.dict(os.environ, {}, clear=True):
            try:
                import spotipy  # noqa: F401
            except ImportError:
                self.skipTest("spotipy not installed")
            with self.assertRaises(SystemExit) as cm:
                spotify_auth.get_client("x")
            self.assertIn("Client ID", str(cm.exception))

    def test_never_reads_a_secret(self):
        for f in os.listdir(SCRIPTS):
            if f.endswith(".py"):
                with open(os.path.join(SCRIPTS, f), encoding="utf-8") as fh:
                    self.assertNotIn("CLIENT_" + "SECRET", fh.read(), f)


if __name__ == "__main__":
    unittest.main()
