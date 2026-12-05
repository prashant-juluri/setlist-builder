# Setlist Builder

**Turn any playlist into a DJ set.** Give Claude a Spotify playlist link, a pasted track list, a screenshot, a rekordbox or Ableton export, or just a few artist names. Setlist Builder orders the tracks into a set with a proper energy arc, keeps the artist mix varied, finds similar artists to fill it out, and builds the result as a new Spotify playlist.

> Setlist Builder is an independent project. It is not affiliated with, endorsed by, or sponsored by Spotify or Anthropic.

## What it does

- **Reads any input.** It accepts Spotify playlists, pasted lists, screenshots, exports or artist names.
- **Asks for a short brief.** It asks once, covering length, vibe (warm-up, sunset, peak-time, after-hours), whether to expand, theme threads, and must-plays.
- **Shapes an energy arc.** The set runs opening → building → main stretch → peak → closing, sized to your runtime.
- **Matches tempo and key, using real data only.** With BPM and key from Spotify **Mix**, rekordbox or Ableton, it keeps neighbouring tracks within ±1 on the Camelot wheel and about ±6% BPM, and flags bigger jumps. Without real data it says the order is provisional. It never guesses.
- **Keeps the artist mix varied.** It allows about 3 tracks per artist at most and never two in a row. Aliases count as one artist.
- **Discovers similar artists.** It runs two rounds of similar-artist lookups to expand a set or build a discovery playlist from one reference artist.
- **Builds the playlist on Spotify.** It always does a dry run first, creates the playlist only when you say go, and never touches your existing playlists.

## Example prompts

- "Turn this playlist into a 90-minute sunset DJ set: https://open.spotify.com/playlist/…"
- "Make a discovery playlist using Rioleval as a reference artist, 1.5 hours, sunset vibe"
- "Expand this set 1.5× with similar artists and keep an Indian folktronica thread"
- *(attach a screenshot)* "Order these as a peak-time set"

Example outputs are in [`skills/setlist-builder/examples/`](skills/setlist-builder/examples/).

## Install

**Claude Code**
```bash
claude plugin marketplace add prashant-juluri/setlist-builder
claude plugin install setlist-builder@setlist-builder
```

**claude.ai and the Claude desktop app:** go to **Customize > Plugins**, add the marketplace `prashant-juluri/setlist-builder`, or upload a zip of this repository. Once the plugin is listed in Anthropic's directory, you can install it from **Discover**.

## Spotify setup

Setlist Builder reaches Spotify in one of two ways, depending on where you use it.

**1. In claude.ai and the desktop app (no setup):** connect the official **Spotify connector** when Claude asks. Claude then creates discovery playlists on your account with it. The connector can't add an exact track list, so for exact sets Claude gives you a set file and the script below.

**2. In Claude Code or your own terminal (exact sets):** the bundled scripts use the Spotify Web API. You'll need your own free Spotify developer app:
1. Go to https://developer.spotify.com/dashboard and click **Create app**.
2. Set the redirect URI to exactly `http://127.0.0.1:8888/callback`, and tick **Web API**.
3. Copy the **Client ID**. No client secret is needed, because the scripts sign in with PKCE.
4. Install the dependency and set the ID:
   ```bash
   pip install spotipy==2.26.0
   export SPOTIFY_CLIENT_ID=your_client_id
   ```
5. The first run opens your browser so you can approve access.

You can run the scripts without Claude:
```bash
cd skills/setlist-builder/scripts
python export_playlist.py https://open.spotify.com/playlist/<ID> > my_input.txt
python build_spotify_playlist.py ../examples/rioleval_sunset_set.txt --name "Sunset Set" --dry-run
python build_spotify_playlist.py ../examples/rioleval_sunset_set.txt --name "Sunset Set"
```

### Set file format
```
# --- Opening ---              comment / section header
Cirrus - Bonobo                a specific track ("Title - Artist", split on the last " - ")
artist: Suduaya   # NEW        that artist's top tracks (--per-artist, default 2)
```

## Data, privacy and network use

- **What the scripts connect to:** only `accounts.spotify.com` (sign-in) and `api.spotify.com` (search, reading the playlist you name, creating a playlist and adding tracks). Nothing is sent anywhere else, and there's no telemetry.
- **Permissions requested:** `playlist-read-private` and `playlist-read-collaborative` for export, and `playlist-modify-private` and `playlist-modify-public` for build. The scripts **only create new playlists**. They never edit, reorder or delete existing ones.
- **Stored on your computer:** the Spotify access token is cached at `~/.cache/setlist-builder/token`. Delete that file to sign out, or revoke access at https://www.spotify.com/account/apps/. No client secret is used or stored.
- **What Claude looks up:** to find similar artists, Claude reads public pages such as last.fm and Spotify's public embed page for a playlist link you share.

## Limitations

- **BPM and key** come from you, through Spotify Mix (Premium), rekordbox or Ableton. Spotify's audio-features API isn't available to new developer apps.
- **The Spotify connector** creates playlists from a description, so it may swap or add tracks. Use the script when you need an exact set.
- **Playlists made by the connector** sometimes don't appear in the Spotify desktop or web app. Copy one on your phone with ⋯ → **Add to other playlist** → **New playlist**.
- **Each script run creates a new playlist,** so always do a dry run first.

## Development

Offline tests use a fake Spotify client, so they need no network or account:
```bash
python -m unittest discover -s tests
claude plugin validate --strict .
```

## License

[Apache-2.0](LICENSE) © 2026 Prashant Juluri
