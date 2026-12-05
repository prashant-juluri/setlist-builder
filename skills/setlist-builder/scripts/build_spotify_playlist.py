#!/usr/bin/env python3
"""Create a NEW private Spotify playlist from a set file. Existing playlists are never changed.

Set file format (play order = file order):
  Title - Artist        one specific track (split on the LAST " - ")
  artist: Name          that artist's top tracks from Spotify search (see --per-artist)
  # comment             ignored, as are blank lines; use for section headers

Setup:
  pip install spotipy==2.26.0
  export SPOTIFY_CLIENT_ID=...      # from developer.spotify.com/dashboard (no secret needed)

Usage:
  python build_spotify_playlist.py set.txt --name "My DJ Set" --dry-run
  python build_spotify_playlist.py set.txt --name "My DJ Set"
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spotify_auth import add_auth_args, get_client  # noqa: E402

SCOPE = "playlist-modify-private playlist-modify-public"


def parse_line(line):
    """Return (title, artist), (None, artist) for an artist: line, or None to skip."""
    line = line.split("  #", 1)[0].strip()  # drop trailing "  # note"
    if not line or line.startswith("#"):
        return None
    if line.lower().startswith("artist:"):
        name = line.split(":", 1)[1].split("#", 1)[0].strip()
        return (None, name) if name else None
    line = re.sub(r"^\d+[.)]\s*", "", line).lstrip("★* ").strip()
    for sep in (" - ", " – ", " — "):
        if sep in line:
            title, artist = line.rsplit(sep, 1)
            return title.strip(), artist.strip()
    return line, ""


def norm(s):
    s = s.lower()
    s = re.sub(r"\(.*?\)|\[.*?\]", " ", s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return " ".join(s.split())


def first_artist(artist):
    return re.split(r",|&| x | feat\.? | ft\.? ", artist, flags=re.I)[0].strip()


def best_match(sp, title, artist, market):
    fa = first_artist(artist)
    queries = ([f'track:"{title}" artist:"{fa}"', f"{title} {fa}"] if fa else []) + [title]
    want_t, want_a = norm(title), norm(fa)
    for q in queries:
        items = sp.search(q=q, type="track", limit=10, market=market).get("tracks", {}).get("items", [])
        for it in items:
            got_t = norm(it["name"])
            names = [norm(a["name"]) for a in it["artists"]]
            t_ok = want_t and (want_t in got_t or got_t in want_t)
            a_ok = not want_a or any(want_a in n or n in want_a for n in names)
            if t_ok and a_ok:
                return it
    return None


def artist_tracks(sp, name, n, market):
    """Top tracks for an artist via search (the top-tracks endpoint is deprecated)."""
    want = norm(name)
    items = sp.search(q=f'artist:"{name}"', type="track", limit=10, market=market).get("tracks", {}).get("items", [])
    picked, seen = [], set()
    for it in items:
        if not any(norm(a["name"]) == want for a in it["artists"]):
            continue
        key = norm(it["name"])
        if key in seen:
            continue
        seen.add(key)
        picked.append(it)
        if len(picked) == n:
            break
    return picked


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="set file")
    ap.add_argument("--name", required=True, help="name of the new playlist")
    ap.add_argument("--description", default="DJ set built with Setlist Builder")
    ap.add_argument("--public", action="store_true", help="make the playlist public (default: private)")
    ap.add_argument("--per-artist", type=int, default=2, help="tracks per 'artist:' line (default 2)")
    ap.add_argument("--market", default=None, help="country code for search, e.g. IN or US (default: your account's)")
    ap.add_argument("--dry-run", action="store_true", help="match tracks only; create nothing")
    add_auth_args(ap)
    args = ap.parse_args()

    with open(args.file, encoding="utf-8") as f:
        wanted = [p for p in (parse_line(l) for l in f) if p]
    if not wanted:
        sys.exit("No tracks found in the set file.")

    sp = get_client(SCOPE, args.client_id)
    market = args.market or "from_token"

    uris, missing = [], []
    for i, (title, artist) in enumerate(wanted, 1):
        if title is None:
            hits = artist_tracks(sp, artist, args.per_artist, market)
            if not hits:
                missing.append(f"artist: {artist}")
                print(f"{i:>3}. MISSING artist {artist}")
                continue
            for t in hits:
                if t["uri"] not in uris:
                    uris.append(t["uri"])
            print(f"{i:>3}. OK      artist {artist}  ->  " + "; ".join(t["name"] for t in hits))
            continue
        hit = best_match(sp, title, artist, market)
        if hit:
            if hit["uri"] not in uris:
                uris.append(hit["uri"])
            who = ", ".join(a["name"] for a in hit["artists"])
            print(f"{i:>3}. OK      {title} - {artist}  ->  {hit['name']} - {who}")
        else:
            missing.append(f"{title} - {artist}")
            print(f"{i:>3}. MISSING {title} - {artist}")

    print(f"\nMatched {len(uris)} tracks from {len(wanted)} lines.")
    if missing:
        print("Not found (fix the set file, or add these by hand in Spotify):")
        for m in missing:
            print("  -", m)

    if args.dry_run:
        print("\nDry run: no playlist created.")
        return
    if not uris:
        sys.exit("Nothing to add.")

    pl = sp.current_user_playlist_create(args.name, public=args.public, description=args.description)
    for start in range(0, len(uris), 100):
        sp.playlist_add_items(pl["id"], uris[start:start + 100])
    print(f"\nCreated '{args.name}' with {len(uris)} tracks: {pl['external_urls']['spotify']}")


if __name__ == "__main__":
    main()
