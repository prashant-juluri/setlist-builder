# Changelog

## 1.0.0 (2026-12-05)

First public release.

- `setlist-builder` skill: turns a Spotify playlist, pasted track list, artist list, screenshot or rekordbox/Ableton export into an ordered DJ set.
  - Energy arc (opening, building, main stretch, peak, closing) shaped to a brief: length, vibe, expansion, theme threads.
  - Artist variety rules that count aliases as one artist.
  - Never guesses BPM or key. Orders by real data from Spotify Mix, rekordbox or Ableton, or marks the order as provisional.
  - Two-round similar-artist discovery.
  - Asks the user to connect the Spotify connector in claude.ai when it isn't connected.
- `export_playlist.py`: exports a Spotify playlist to a set file.
- `build_spotify_playlist.py`: creates a new private Spotify playlist from a set file, with a dry run, `artist:` lines for top tracks, and a report of unmatched tracks.
- Spotify sign-in uses PKCE and needs only a Client ID, with no client secret.
