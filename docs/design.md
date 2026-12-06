# Omusic design

Status: agreed, including the playback-mode follow-up. The user confirmed shared understanding and requested documentation updates only, without implementation. [Issue #1](https://github.com/thokem74/omusic/issues/1) records the original first-version specification; the playback contract below supersedes its single-queue rules. The playback-mode changes are not implemented or verified.

## Confirmed decisions

- Build a terminal user interface for the user's local MP3 collection.
- Primary browsing flow: artist → album → tracks, with quick search available throughout.
- Follow the active Omarchy theme.
- Support launching from the desktop app launcher or a shortcut.
- Support desktop media keys and expose the current track to desktop media controls.
- Closing the TUI stops playback; playback does not continue in the background.
- Browse and play existing files without modifying them.
- Tag editing, file renaming, downloading, and streaming are outside the first version.
- Browse using artist, album, and track-number tags; fall back to folder names and filenames when tags are missing.
- Album and browser-track playback use album mode and preserve the queue. Only `a` appends the selected album or track; see [Playback modes](#playback-modes) for the full contract.
- Restore browsing position, volume, and queue across launches; remain stopped until the user starts playback.
- Use a compact artist/album/track browser with a bottom playback strip, arrow keys and Vim-style navigation, `/` for search, and a visible help shortcut.
- Selected UX: A — Library from the five-variant prototype comparison. Use three columns for artists → albums → tracks, with the playback strip at the bottom.
- Include seeking, volume, previous/next, shuffle, and repeat off/track/queue.
- Support one or more configurable collection folders, defaulting to ~/Music; offer folder selection when no tracks are found. The actual collection path has not been supplied.
- Scan in the background at startup, showing previously indexed music immediately; provide manual rescanning. Continuous filesystem watching is deferred.
- Search artists, albums, and tracks across the collection. Artist and album results open for browsing; playing a track result enters album mode at that track and preserves the queue.
- Restore the current track and its playback position, waiting for explicit play after launch.
- Show an error and skip missing or corrupt tracks; retain errors for inspection. Exhausting playable queue entries returns to album mode, including under repeat modes. Stop if album mode has no playable tracks remaining.
- Allow viewing, removing, reordering, and clearing queue entries. During queue playback, removing the active entry advances to the next entry or returns to album mode if none follows. Queue editing during album mode leaves playback running. Saved named playlists are deferred.
- Prefer album artist for grouping, retain compilations as albums, and order tracks by disc then track number. Without usable tags, treat each folder as an album.
- Keep distinct files as distinct tracks even when tags match; avoid duplicate discovery of the same file through overlapping collection roots.
- Shuffle applies only in queue mode, preserving the visible queue order and current playback and visiting each remaining entry once before repeating. Disabling shuffle returns to normal queue order. Repeat-queue applies only in queue mode; repeat-track applies in either mode.
- Permit one active Omusic session per user; repeated launches focus the existing window where possible instead of producing competing audio.
- Apply Omarchy theme changes live, with standard terminal colors as fallback. Adapt to narrow windows by reducing browser columns while retaining playback controls.
- Album artwork and visualizers are outside version one.
- Implement in Rust with Ratatui, a private mpv subprocess for playback, and SQLite for the collection index and session. Omusic owns the queue and desktop integration and stops its playback subprocess when the interface exits.
- Follow official Rust style guidance, naming conventions, and tooling under the agreed policy in docs/development.md. Use default rustfmt formatting, required local and CI checks, compiler/default Clippy warnings as failures, and an exact stable toolchain pin with rustfmt and Clippy. Additional lint groups are selective; nightly features require a separate decision.
- Target the user's Omarchy machine first with an Arch package, launcher entry, and documented optional shortcut; retain ordinary Linux terminal usage.
- Keep albums in different folders separate even when tags match, while keeping disc subfolders belonging to one album together.
- Preserve indexed tracks and queue entries when a collection root is temporarily unavailable. Remove vanished tracks from the browser only following a successful scan of their available root; unavailable queued entries follow the normal skip-and-report rule.
- Previous restarts the current track after more than three seconds of playback; otherwise it moves to the previous track. Clearing during queue playback returns to album mode; clearing during album mode leaves playback running.
- Initial verification uses generated MP3 fixtures. Verification against the user's actual collection remains pending until its location is available.

## Verified local integration context

- The repository initially contains only an empty AGENTS.md.
- Omarchy is installed at /usr/share/omarchy.
- The current theme's semantic colors are in ~/.local/state/omarchy/current/theme/colors.toml. Theme switching replaces the directory, so live reload must account for directory replacement.
- The preferred terminal is Ghostty. Omarchy provides terminal launch and launch-or-focus helpers with app identity support.
- The Omarchy shell consumes MPRIS for desktop media controls. Merely starting a playback executable does not establish MPRIS support.
- mpv and libmpv are installed. The selected playback implementation uses an mpv subprocess.
- The configured XDG music directory is /home/thokem/Music; it exists but is empty. Actual collection location is unresolved.
- Rust/Cargo, Go, Python, and ffprobe are installed.

## Acceptance criteria

- Browse and search a fixture collection covering tagged albums, compilations, multiple discs, separate editions, missing tags, and overlapping collection roots.
- Album playback, track search playback, queue editing, shuffle, repeat, seeking, volume, and previous/next obey the confirmed rules.
- With Albums active, `a` appends the complete selected album in disc/track order; with Tracks active it appends only the selected track. Adding to an empty or nonempty queue leaves playback unchanged, including during queue playback. Playback actions do not add or replace queue entries.
- Enter on a queue entry starts queue mode from that entry onward; highlighting alone does not play. Finished entries remain available. Entries appended during queue playback are included in subsequent traversal.
- Queue completion, clearing during queue playback, or removal of the final active queue entry enters album mode at the browser selection and position zero, using the last active browser column as defined below. With repeat-queue enabled, natural completion loops instead while playable queue entries remain.
- Starting a browser track, album, or track search result switches to album mode and preserves all queue entries. Album mode advances across tracks, albums, and album artists in collection order without duplicating Appears on contributions, then stops at collection end.
- Verify queue edits during album playback leave playback running, shuffle and repeat-queue affect only queue mode, and repeat-track works in either mode. Space pauses/resumes the current mode or starts album mode from the browser selection if no playback has been started.
- Exiting the TUI stops its playback subprocess. Reopening restores the stopped session, including playback mode, current track, and playback position; Space resumes that mode at the saved position.
- Missing or corrupt tracks report errors and do not prevent subsequent playable tracks from playing. Exhausting playable queue entries returns to album mode even under repeat; failed entries must not cause endless retries. Album mode stops if no playable tracks remain.
- A temporarily unavailable collection root retains its index and queue entries; a successful rescan of an available root reconciles deleted tracks.
- Desktop media controls operate through MPRIS and show the current track. A repeated launch does not create competing playback.
- Live theme changes and terminal resizing retain a usable interface, with terminal-color fallback outside Omarchy.
- The Arch package installs the executable and launcher entry; documentation explains collection configuration, controls, optional shortcut setup, and runtime dependencies.
- Verify against the real collection when its location becomes available; report fixture-only validation as such until then.

## Albums with different artists

The user confirmed the following refinements in a follow-up design interview:

- Album artist and track artist are separate concepts. A compilation credited to Various Artists remains one complete album; differing track artists and guest credits do not split a coherent album.
- Show each track's artist in album track lists, the queue, search results, and the playback strip when it differs from the album artist.
- An artist's browser page includes an Appears on section for compilations and collaborations credited to other album artists. Opening one shows the complete album with that artist's tracks highlighted.
- Label the first browser column **Album artists** and populate it only with resolved album display credits. Artists credited only on individual tracks remain searchable; opening their artist search result shows their Appears on browsing context without adding them to the Album artists column. Artists with album credits retain their Appears on section as well. The existing missing/conflicting album-artist fallback rules below still apply to column membership.
- Verify that a compilation's track-only contributors are absent from Album artists but remain reachable through artist search, with complete albums and contribution highlighting. Also verify that inferred album artists and Various Artists remain in the column under the existing fallback rules.
- Verification must cover a compilation with multiple track artists and an album with guest credits, including track-credit display and Appears on navigation.
- When all album-artist credits are absent, use the shared track-artist credit if every track has the same nonempty credit; otherwise display Various Artists. This is an inferred display credit and does not modify file tags.
- When album-artist credits conflict within an otherwise coherent album, keep the album intact, display Various Artists, show a metadata warning, and preserve original credits. Differing track-artist credits alone are not a metadata error.
- Recognize separate contributors when the metadata explicitly lists them. Preserve combined credits such as A feat. B as written without guessing at separators. The full credit remains searchable; only explicitly identified contributors get individual artist pages and Appears on membership.
- Verification must cover absent and conflicting album-artist credits, explicitly listed contributors, and combined credits or band names containing punctuation. Inferred display credits and warnings must leave the source files unchanged.

The user confirmed all album-credit refinements. Opening an album from Appears on retains the existing full-album browsing and playback rules; highlighted contributions do not filter or replace the album's contents.

## Playback modes

The user confirmed the following replacement for the original single-queue playback model, including all seven clarification answers and final shared understanding. These rules are the agreed target behavior; implementation remains pending by explicit user request.

- Album mode is the default. Advance through tracks in disc/track order, then albums in browser order within the album artist, then album artists in browser order. Stop after the final track of the collection. Play compilations once under their album artist; Appears on does not duplicate traversal.
- Only `a` adds entries to the queue. With the albums column active, add the selected complete album; with the tracks column active, add the selected track. Adding preserves existing entries.
- Adding with `a` only appends, including when the queue was empty. It does not start queue mode or interrupt current playback.
- Retain finished queue entries until removal or clearing. Explicitly playing a retained entry reactivates queue mode and continues from that entry onward; moving the selection highlight alone does not start playback.
- Queue completion enters album mode using the browser selection at completion: if the tracks column was last active, start the selected track; if the albums column was last active, start the selected album's first track; if the Album artists column was last active, start the first track of the selected album artist's first album in browser order. Start at position zero rather than resuming an interrupted position. This rule also determines the initial album-mode target when Space starts playback from the browser selection.
- While queue mode is active, `a` can append albums or tracks for subsequent playback.
- Explicitly starting a track in the tracks column ends queue mode and starts album mode at that track. Preserve all queue entries for later playback; this action does not add queue entries.
- Starting an album or playing a track search result also enters album mode and preserves the queue. An album starts at its first track; a track search result starts at that track. Continue normal collection traversal afterward.
- Shuffle and repeat-queue apply only in queue mode. Repeat-track applies in either mode. Repeat-queue loops instead of returning to album mode while playable queue entries remain, until disabled or playback switches modes. Exhausting playable queue entries through failures returns to album mode even under repeat; failed entries must not cause endless retries. Album mode otherwise retains normal collection order and stops if no playable tracks remain.
- Removing the active queue entry advances to a subsequent queue entry when available. Removing the final active entry or clearing the queue during queue playback returns to album mode using the same browser-selection rule as natural completion. Editing or clearing the queue during album mode leaves playback running.
- Space pauses or resumes the current playback mode. Enter on a queue entry explicitly activates queue mode. If no playback has been started, Space starts album mode from the browser selection.
- Remember playback mode, current track, and playback position across launches along with the existing session state. Reopen stopped; Space resumes the remembered mode at the saved position.

No application behavior has been changed or tested for this follow-up. The original issue #1 and prior verification records describe the earlier implementation; they are not evidence that these playback-mode acceptance criteria pass.

## Handoff

### UX prototype comparison

The user selected **A — Library**, the three-column artists → albums → tracks layout with a bottom playback strip. This settles the layout comparison; the remaining agreed behavior above still applies. The user did not provide an additional rationale or request a combination with other variants.

The throwaway browser simulation is preserved on the local `prototype/ux-library` branch at commit `94dac23ae233eae69434b72e2b4a110db29f3b8a`. Its `prototype-ux/README.md` explains the comparison, and variant A is the visual reference. The production implementation is a Rust TUI; the browser prototypes are removed from the implementation branch.

The [interview answer audit](interview-audit.md) reconciles the original 37 questions and the completed playback-mode follow-up with the user's answers. No previously asked design question remains unanswered.

The original design interview and the follow-up interviews on album credits and Rust development policy are complete. The actual collection path is still unknown; it does not block implementation or fixture-based verification. Routine implementation details may be chosen within the confirmed behavior. Revisit this design if implementation reveals a consequential trade-off that changes the user experience.
