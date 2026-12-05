# Changelog

## 1.1.0 (2026-12-05)

Sets are now delivered as Spotify links to paste into a playlist. You no longer need a Spotify developer app.

- `setlist-builder` skill: turns a Spotify playlist, a pasted track list, an artist list, a screenshot or a rekordbox/Ableton export into an ordered DJ set.
  - Shapes an energy arc to a brief (length, vibe, expansion, theme threads): opening, building, main stretch, peak, closing.
  - Applies artist variety rules, counting aliases as one artist only when a source confirms they're the same producer.
  - Never guesses BPM or key. It orders tracks by real data from Spotify Mix, rekordbox or Ableton, or marks the order as provisional.
  - Finds similar artists in two rounds.
  - Delivers the set as a block of Spotify track links, in play order, to paste into an empty playlist in the Spotify desktop app. No developer app or API key needed.
  - Asks the user to connect the Spotify connector when it isn't connected, and falls back to web search for track links if they decline.
  - Can also generate a loose discovery playlist with the Spotify connector.
  - Explains how to smooth transitions: use Spotify Mix where the playlist offers it, otherwise Crossfade.

### Removed
- `build_spotify_playlist.py`, `export_playlist.py` and the developer-app setup. Spotify search through the connector and the paste-in link block replace them.
- The alias-rule example that named specific artists. Claude now confirms aliases from a source instead.

## 1.0.0 (2026-12-05)

First public release. It built playlists through the Spotify Web API with bundled Python scripts, which needed your own Spotify developer app.
