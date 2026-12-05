# Setlist Builder

**Turn any playlist into a DJ set.** Give Claude a Spotify playlist link, a pasted track list, a screenshot, a rekordbox or Ableton export, or just a few artist names. Setlist Builder orders the tracks into a set with a proper energy arc, keeps the artist mix varied, and finds similar artists to fill it out. You get the result as a block of Spotify links: paste it into an empty playlist and the whole set is there, in order.

There's no developer account, API key or script to install.

> Setlist Builder is an independent project. It is not affiliated with, endorsed by, or sponsored by Spotify or Anthropic.

## What it does

- **Reads any input.** It takes Spotify playlists, pasted lists, screenshots, exports or artist names.
- **Asks for a short brief, once.** It covers length, vibe (warm-up, sunset, peak-time, after-hours), whether to expand, theme threads and must-plays.
- **Shapes an energy arc.** The set runs opening → building → main stretch → peak → closing, sized to your runtime.
- **Matches tempo and key with real data only.** Give it BPM and key from Spotify **Mix**, rekordbox or Ableton, and it keeps neighbouring tracks within ±1 on the Camelot wheel and about ±6% BPM, flagging bigger jumps. Without real data, it tells you the order is provisional. It never guesses.
- **Keeps the artist mix varied.** It allows about 3 tracks per artist at most, never two in a row. Aliases count as one artist, but only when a source confirms they're the same producer.
- **Discovers similar artists.** It looks up similar artists in two rounds, to expand a set or to build a discovery set from one reference artist.
- **Delivers paste-ready Spotify links.** It gives you one link per track, in play order, and lists any track it couldn't match along with a suggested alternative.

## Example prompts

- "Turn this playlist into a 90-minute sunset DJ set: https://open.spotify.com/playlist/…"
- "Make a 1.5-hour sunset discovery set using Rioleval as a reference artist"
- "Expand this set 1.5× with similar artists and keep an Indian folktronica thread"
- *(attach a screenshot)* "Order these as a peak-time set"

You can see what a reply looks like in [`skills/setlist-builder/examples/`](skills/setlist-builder/examples/).

## Install

**claude.ai and the Claude desktop app:** go to **Customize > Plugins** and add the marketplace `prashant-juluri/setlist-builder`, or upload a zip of this repository. Once the plugin is listed in Anthropic's directory, you'll also find it under **Discover**.

**Claude Code**
```bash
claude plugin marketplace add prashant-juluri/setlist-builder
claude plugin install setlist-builder@setlist-builder
```

## Getting the set into Spotify

1. **Connect the Spotify connector when Claude asks.** It's the official one in claude.ai, and Claude uses it to look up the exact link for every track. If you'd rather not connect it, Claude falls back to web search, which misses some tracks.
2. **Copy the link block** from Claude's reply.
3. **In the Spotify desktop app,** create a new playlist, click inside its empty track area, and paste with ⌘V on a Mac or Ctrl+V on Windows. The tracks appear in play order.
4. **Smooth the transitions.**
   - **If your playlist shows a Mix button,** tap it to get beat-matched transitions and see each track's BPM and key. Send Claude screenshots of that list and it will re-order the set using the real data.
   - **If there's no Mix button,** turn on **Crossfade** (Spotify Premium) and set it to around 6–10 seconds. On desktop, go to profile picture → **Settings** → **Playback** → **Crossfade songs**. On mobile, go to **Settings** → **Playback** → **Crossfade**.

For a quick, loose discovery playlist instead of an exact set, ask Claude to *generate* one. The Spotify connector creates it on your account, with Spotify choosing the tracks.

## Data, privacy and network use

- **The plugin itself contains no code.** It's a single skill made of instructions and examples, and it runs no scripts, installs nothing and has no telemetry.
- **What Claude looks up:** Spotify's public embed page for any playlist link you share, plus public pages such as last.fm to find similar artists.
- **What goes through the Spotify connector:** track searches, and generating or saving a playlist when you ask for one. The connector is Spotify's official integration for claude.ai, and you can disconnect it at any time under Settings > Connectors.
- **Your playlists are never edited, reordered or deleted.** The connector can't do those things anyway.

## Limitations

- **Pasting links into a playlist only works in the Spotify desktop app,** not on your phone.
- **BPM and key** have to come from you, through Spotify Mix, rekordbox or Ableton.
- **Spotify Mix and Automix** aren't available on every playlist or account. Crossfade works everywhere on Premium, but it doesn't beat-match.
- **Track matching** works best with the Spotify connector connected. Web search misses some tracks, and Claude lists every miss.
- **Generated discovery playlists** sometimes don't appear in the desktop or web app. You can copy one on your phone with ⋯ → **Add to other playlist** → **New playlist**.

## Contributing

Issues and pull requests are welcome at https://github.com/prashant-juluri/setlist-builder/issues. Before opening a pull request, run `claude plugin validate --strict .`

## License

[Apache-2.0](LICENSE) © 2026 Prashant Juluri
