---
name: setlist-builder
description: Turn any playlist, track list or artist list (Spotify link, paste, screenshot, export) into an ordered DJ set with an energy arc and similar-artist discovery, ready to paste into Spotify.
---

# Setlist Builder: input list → DJ set → Spotify

Use this skill when the user gives you tracks or artists in any form and wants a DJ set: ordered, trimmed, expanded, or turned into a Spotify playlist.

**How the set reaches Spotify:** use the Spotify connector's `search` to find each track's link, then give the user one block of `https://open.spotify.com/track/<id>` links in play order. The user pastes that block into an empty playlist in the Spotify desktop app, and the tracks land in exactly that order. You need no developer app, API key or script.

Never ask the user for a Spotify password or token.

## 0. Check the Spotify connector first
1. **Look for the Spotify connector's tools** (names containing `Spotify`, such as `search`, `generate_playlist` and `save_to_library`), whether loaded or deferred. Load deferred ones with ToolSearch (`+spotify`).
2. **If they're missing, ask the user to connect Spotify, once:**
   - Call `SearchMcpRegistry` with `["spotify", "playlist", "music"]`, then `SuggestConnectors` with the Spotify result's `directoryUuid`. This shows a one-click connect card. Load these tools with ToolSearch if they're deferred.
   - In one line, say what connecting unlocks: exact track links for the paste-in playlist, similar-artist search, and generated discovery playlists. **Wait for the user's answer** before step 6.
   - If the user declines, or the registry has no Spotify entry, carry on with the fallback in step 6.
3. **If a Spotify call fails with a sign-in error,** ask the user to reconnect from the card or under Settings > Connectors. Retry once, only after they confirm.
4. Ask at most once per conversation. If the user ignores the card, continue with the fallback.

## 1. Get the input
Normalise whatever you're given into `Title - Artist` lines. When there are only artist names, start from the artists.
- **Spotify playlist link:** WebFetch `https://open.spotify.com/embed/playlist/<ID>`. The ID is the 22 characters after `/playlist/`. The normal playlist page shows no tracks.
- **Pasted text, CSV, rekordbox or Ableton export, or a screenshot:** read it and normalise it.
- Record each track's duration where you have it, and add them up for the runtime.

## 2. Get the brief (one question, only for what's missing)
Ask about: length; vibe and setting (warm-up, sunset, peak-time, after-hours); expansion (input only, or grow it, e.g. 1.5×); theme threads (a regional sound, vocals, a label); must-plays; and anything to drop. If the user says "just do it", default to the input's length, no expansion and the standard arc.

## 3. BPM and key: never guess
- Use real data only: export columns, BPM shown in search results, or screenshots from Spotify **Mix**, rekordbox or Ableton.
- Web BPM sites rarely cover niche electronic music, and they often return a different track with the same name. Accept a value only when both artist and title match.
- If you have no data, order the set by genre and feel, and tell the user the order is **provisional**.

## 4. Shape the set
- **Energy arc:** Opening (ambient or downtempo) → Building → Main stretch (steady four-on-the-floor) → Peak → Closing. That's roughly 15/20/35/20/10% of the runtime. Fit the shape to the brief: a warm-up never peaks hard, and an after-hours set stays deep.
- **With BPM and key data:** keep each pair of neighbouring tracks within ±1 on the Camelot wheel (same number, ±1, or A↔B) and within about ±6% BPM. Flag any bigger jump and suggest a breakdown or echo-out transition there.
- **Artist variety:** at most about 3 tracks per artist, and never two in a row from the same artist. **Count aliases as one artist.** When one or two names dominate the list, search whether several of them are the same producer: aliases, side projects, or a duo that includes one of the other artists. Count those together. Tell the user which names you grouped and which source confirmed it. Don't group names on a guess. List every track you cut. If the cuts bring the runtime below the brief, say so and offer to fill the gap (step 5).
- **Long tracks** (8 minutes or more) go at the end of a section or at the peak.
- **Theme threads** stay together in the main stretch. Folk or classical instruments over a four-on-the-floor beat blend best. Tracks with looser tempos work as short moments.

## 5. Expand (if asked)
- **Two rounds of similar artists:** look up the input's main artists on last.fm at `https://www.last.fm/music/<Artist>/+similar`, then do the same for the best results from round one. Many last.fm pages fail to load, so fall back to the connector's `search` ("artists similar to X") or web search. Artists' own curated playlists and genre playlists are good sources too.
- Drop anything that clashes with the brief, such as hard techno in a downtempo set or 180 BPM psytrance in a 120 BPM set.
- For each new artist, pick 1–2 tracks in step 6. Choose their best-known tracks that fit the section, not just their most popular ones.
- Mark additions with ★.

## 6. Find each track's Spotify link
**With the connector:** for every track in play order, call `search` with `Title Artist`.
- Accept a result only when the title matches, ignoring "(Original Mix)", "- Radio Edit" and similar suffixes, and at least one artist matches. Prefer the original version unless the input names a remix or edit.
- Turn `spotify:track:<id>` URIs, or URLs with tracking parameters, into the plain form `https://open.spotify.com/track/<id>`.
- For a new artist, search for the artist and pick their tracks from the results.
- Keep a list of tracks you couldn't match, and offer the closest alternative for each.

**Without the connector (fallback):** use WebSearch restricted to `open.spotify.com` with `"<Title>" <Artist>`. Use only `open.spotify.com/track/` results whose page title shows the same song and artist. Coverage is patchy, so list every miss, and tell the user that connecting Spotify gives complete results.

## 7. Deliver the set
In the reply, give:
1. **The running order:** a numbered list under section headers, with ★ for additions and BPM and key where known.
2. **"Cut:"**, listing what you removed and why.
3. **The estimated runtime:** the sum of durations, or about 5 minutes per track, minus overlaps.
4. **The paste block:** one code block with only the track links, one per line, in play order. Nothing else goes inside the block.
5. **Any tracks you couldn't match,** each with a suggested alternative.

For sets over about 40 tracks, also send the link list as a `.txt` file.

## 8. Tell the user how to paste it into Spotify
1. Open the Spotify **desktop app**. Pasting links into a playlist is a desktop feature.
2. Create a new playlist, name it, and click inside its empty track area.
3. Paste with ⌘V on a Mac or Ctrl+V on Windows. The tracks appear in play order.
4. **Set up smooth transitions.** Spotify's beat-matched mixing features aren't available on every playlist or account, so word this conditionally:
   - **If the playlist shows a Mix button,** tap it. Mix adds beat-matched transitions and shows each track's **BPM and key**. If the user sends you screenshots of that list, go back to step 4 and re-order with real data.
   - **If there's no Mix button,** have the user turn on **Crossfade** instead (Spotify Premium). On desktop, it's under profile picture → **Settings** → **Playback** → **Crossfade songs**. On mobile, it's under **Settings** → **Playback** → **Crossfade**. A length of 6–10 seconds suits most DJ-style sets. Crossfade doesn't beat-match and doesn't show BPM or key, so the order stays provisional unless the user brings data from rekordbox or Ableton.
   - Don't promise **Automix**. Spotify offers it only on select Spotify playlists, not on playlists the user makes.

**Quick alternative for a discovery playlist:** if the user wants a loose discovery playlist rather than an exact set, call `generate_playlist` with a prompt like "Create a 90-minute <vibe> DJ set playlist called '<name>': open with …, build with …, peak with …, 1–2 tracks per artist". Spotify picks the tracks itself. Call `save_to_library` with the returned URI only when the user asks. These AI-generated playlists sometimes don't show up in the desktop or web app. If that happens, the user can copy one on their phone with ⋯ → **Add to other playlist** → **New playlist**.

## Rules
- Never edit, reorder or delete the user's existing playlists. The connector can't do these anyway, so tell the user how to do them in the Spotify app.
- Never put a track link in the paste block unless you matched it to the intended track.
