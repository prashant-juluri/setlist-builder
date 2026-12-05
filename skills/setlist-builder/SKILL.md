---
name: setlist-builder
description: Turn any playlist, track list or artist list (Spotify link, paste, screenshot, export) into an ordered DJ set with an energy arc and similar-artist discovery, then build it on Spotify.
---

# Setlist Builder: input list → DJ set

Use this when the user gives you tracks or artists in any form and wants a DJ set: ordered, trimmed, expanded, or built as a Spotify playlist.

The scripts are in this skill's `scripts/` folder. In a plugin install, that is `${CLAUDE_PLUGIN_ROOT}/skills/setlist-builder/scripts/`.

## Where you are running decides what you can do

| | Claude Code / a shell on the user's computer | claude.ai chat or Desktop (cloud) |
|---|---|---|
| Spotify Web API (`scripts/*.py`) | **Run the scripts.** | Usually blocked from the cloud sandbox, so give the user the set file and scripts to run. |
| Spotify connector | Not needed. | `search`, `generate_playlist`, `save_to_library`. It **cannot add exact tracks** to a playlist, and `generate_playlist` treats a track list as a loose description. |
| Output | A new playlist on Spotify | The set file, plus a connector-generated playlist or the scripts |

Never ask the user to paste a password, token or client secret into chat, and never print one. The scripts need only a Spotify **Client ID**, which is not a secret.

## 0. Check the Spotify connector first (claude.ai / Desktop only)
1. **Look for Spotify connector tools** (names containing `Spotify`), loaded or deferred. Load deferred ones with ToolSearch (`+spotify`).
2. **If they're missing, ask the user to connect Spotify, once:**
   - Call `SearchMcpRegistry` with `["spotify", "playlist", "music"]`, then `SuggestConnectors` with the Spotify result's `directoryUuid`. This shows a one-click connect card. Load those tools with ToolSearch if they're deferred.
   - In one line, say what connecting unlocks: playlists created and saved on the user's account, and similar-artist search. **Wait for the user's answer** before building anything on Spotify.
   - If the user declines, or there's no Spotify entry in the registry, continue without it: deliver the set file and the scripts (step 7).
3. **If a call fails with a sign-in error,** ask the user to reconnect from the card or under Settings > Connectors. Retry once, after they confirm.
4. Ask only once per conversation. If the user ignores the card, continue without it.

In Claude Code, skip this step.

## 1. Get the input
Turn whatever you're given into `Title - Artist` lines. Use `artist: Name` lines when there are only artist names.
- **Spotify playlist link:** in a shell, run `python scripts/export_playlist.py <url>`. In the cloud, WebFetch `https://open.spotify.com/embed/playlist/<ID>`. The ID is the 22 characters after `/playlist/`. The normal playlist page shows no tracks.
- **Pasted text, CSV, rekordbox or Ableton export, or a screenshot:** read it and normalise it.
- Record durations where you have them, and add them up to get the runtime.

## 2. Get the brief (one question, only for what's missing)
Ask about: length, vibe and setting (warm-up, sunset, peak-time, after-hours), expansion (input only, or grow it, e.g. 1.5×), theme threads (a regional sound, vocals, a label), must-plays, and anything to drop. If the user says "just do it", default to the input's length, no expansion and the standard arc.

## 3. BPM and key: never guess
- Use real data only: export columns, Spotify search results that show BPM, or screenshots from Spotify **Mix**, rekordbox or Ableton.
- Web BPM sites rarely cover niche electronic music, and they often return a different track with the same name. Accept a result only when both artist and title match.
- Without data, order by genre and feel, say the order is **provisional**, and put `# PROVISIONAL ORDER: no BPM/key data` at the top of the set file.

## 4. Shape the set
- **Energy arc:** Opening (ambient/downtempo) → Building → Main stretch (steady four-on-the-floor) → Peak → Closing. That's roughly 15/20/35/20/10% of the runtime. Adapt it to the brief: a warm-up never peaks hard, and after-hours stays deep.
- **With data:** keep neighbours within ±1 on the Camelot wheel (same number, ±1, or A↔B) and within about ±6% BPM. Put `# JUMP: breakdown/echo-out` before any bigger jump.
- **Artist variety:** at most about 3 tracks per artist, never two in a row. **Count aliases as one artist.** When one or two names dominate the list, search whether several of the names are the same producer: aliases, side projects, or a duo containing one of the other artists. Count them together, and tell the user which names you grouped and the source that confirmed it. Don't group names on a guess. List every cut track. If the cuts bring the runtime below the brief, say so and offer to fill the gap (step 5).
- **Long tracks** (8 min or more) go at the end of a section or at the peak.
- **Theme threads** stay together in the main stretch. Folk or classical instruments over a four-on-the-floor beat blend best. Tracks with looser tempos work as short moments.

## 5. Expand (if asked)
- **Two rounds of similar artists:** look up the input's main artists on last.fm `https://www.last.fm/music/<Artist>/+similar`, then do the same for the best round-one results. Many last.fm pages fail to load, so fall back to web search or the connector's `search` ("artists similar to X"). Artists' own curated playlists and genre playlists are good sources too.
- Drop anything that clashes with the brief (e.g. hard techno in a downtempo set, or 180 BPM psytrance in a 120 BPM set).
- **Name a specific track only if you've confirmed it exists.** Otherwise write `artist: Name`, which the build script turns into that artist's top tracks.
- Mark additions with ★ in the reply and `# NEW` in the set file.

## 6. Deliver the set
Write `<set-name>.txt` in play order, with `#` comment lines for section headers, jumps, open slots, and a final `# Cut:` line. A note after a track goes after two spaces and `#`. See `examples/`.

In the reply, give a numbered list under section headers, with ★ for additions, a "Cut:" line, and the estimated runtime (about 5 minutes per track, minus overlaps). Keep the list in the reply, not in a separate document.

## 7. Build on Spotify

**With a shell (Claude Code or the user's computer):**
1. **One-time setup, done by the user:**
   - Create an app at developer.spotify.com/dashboard. Set the redirect URI to `http://127.0.0.1:8888/callback` (the loopback IP, not `localhost`) and tick **Web API**.
   - Copy the **Client ID**. No secret is needed, because the scripts sign in with PKCE.
   - Run `pip install spotipy==2.26.0` and `export SPOTIFY_CLIENT_ID=<id>`, or pass `--client-id` to the scripts.
2. **Always dry-run first:** `python scripts/build_spotify_playlist.py set.txt --name "<Set>" --dry-run`. Show the user any `MISSING` lines and any wrong matches. Fix the file and repeat.
3. **Create the playlist only after the user says go,** by running the same command without `--dry-run`. Each run creates a new playlist, so never re-run without asking. Flags: `--per-artist N` (default 2), `--public`, `--market IN`.
4. **The first run opens a browser for Spotify sign-in.** The token is cached at `~/.cache/setlist-builder/token`, and deleting that file signs the user out.

**In claude.ai / Desktop (cloud):**
- **Discovery playlist from artist names:** `generate_playlist` with a prompt like "Create a 90-minute <vibe> DJ set playlist called '<name>': open with …, build with …, peak with …, 1–2 tracks per artist". Call `save_to_library` with the returned URI only when the user asks.
- **Exact set:** send the user the set file and the scripts, with the setup steps above. If the user has Claude Code, they can run the plugin there.
- **AI-generated playlists may not show in the Spotify desktop or web app,** even though they're on the account. If so, tell the user to open the playlist on their phone, tap ⋯ → **Add to other playlist** → **New playlist**, or use the script.
- **The connector can't make a playlist public, turn on Mix, reorder tracks or edit a playlist.** Tell the user how to do these in the Spotify app.

## 8. After it's built
Tell the user to open the playlist and tap **Mix** (Spotify Premium, playlists they own). Mix adds beat-matched transitions and shows each track's **BPM and key**. If the user sends screenshots of that list, go back to step 4 and re-order with real data.

## Rules
- Only create playlists. Never edit, reorder or delete existing ones.
- Don't rely on Spotify's audio-features or top-tracks endpoints. Both are deprecated, and the scripts use search instead.
- On a 429 rate-limit error, wait and retry. The client already retries three times.
