#!/usr/bin/env python3
"""Export a Spotify playlist to a set file ("Title - Artist  # duration" per line).

Reads only; nothing is changed. Prints to stdout.

Usage:
  python export_playlist.py https://open.spotify.com/playlist/<ID> > input.txt
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spotify_auth import add_auth_args, get_client  # noqa: E402

SCOPE = "playlist-read-private playlist-read-collaborative"


def playlist_id(s):
    m = re.search(r"playlist[/:]([A-Za-z0-9]{22})", s)
    return m.group(1) if m else s.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("playlist", help="playlist URL, URI or ID")
    add_auth_args(ap)
    args = ap.parse_args()

    sp = get_client(SCOPE, args.client_id)
    pid = playlist_id(args.playlist)
    name = sp.playlist(pid, fields="name")["name"]

    tracks, res = [], sp.playlist_items(pid, additional_types=("track",))
    while res:
        for it in res.get("items", []):
            t = it.get("track") or it.get("item")
            if t and t.get("type") == "track":
                tracks.append(t)
        res = sp.next(res) if res.get("next") else None

    total = 0
    print(f"# {name} ({len(tracks)} tracks)")
    for t in tracks:
        secs = t["duration_ms"] // 1000
        total += secs
        artists = ", ".join(a["name"] for a in t["artists"])
        print(f"{t['name']} - {artists}  # {secs // 60}:{secs % 60:02d}")
    print(f"# total runtime {total // 3600}h {total % 3600 // 60}m")


if __name__ == "__main__":
    main()
