Verification records are scoped to their issue. Issues #1–#3 describe the implementation before the [playback-mode follow-up](design.md#playback-modes); issue #4 records validation of the replacement playback contract.

# Issue #1 verification

Implemented [Omusic v1](https://github.com/thokem74/omusic/issues/1) on the current `main` branch. The selected UX prototype is preserved on local branch `prototype/ux-library`; production code is Rust.

## Required gates

The pinned Rust 1.98.1 toolchain passed formatting, all-target compilation, Clippy with warnings denied, workspace tests including documentation-test discovery, and documentation generation with warnings denied. The full suite passed once after the review fixes: ten application-session tests and two process integration tests.

Session tests use generated MP3s and real scratch SQLite storage. They cover compilation/multidisc grouping, editions, credit fallbacks, contributors, overlapping roots, queue edits and restored position/volume, search playback, controls, failure exhaustion under repeat, shuffle invariants, and disconnected roots.

The isolated process checks exercise the real terminal, mpv with audio-free decoding, MPRIS metadata and controls, seek, queue clearing, resizing, repeated launch, restored-but-stopped startup, normal exit, and SIGHUP cleanup. A protocol fixture reproduces a delayed EOF during track replacement and verifies that it cannot skip the replacement track.

## Review

Two independent reviews compared the implementation with starting commit `94dac23ae233eae69434b72e2b4a110db29f3b8a` and issue #1.

- Standards: two maintainability judgments were addressed by centralizing artist album membership and MPRIS repeat conversion. Follow-up review reported no manually actionable unresolved findings.
- Spec: two correctness findings were fixed with regressions that failed before the fixes: folder requests dropped during an active scan, and delayed mpv events attributed to a replacement track. Follow-up review reported no unresolved material findings or serious new regressions.

## Package

Built the x86_64 Arch package at `target/package/omusic-0.1.0-1-x86_64.pkg.tar.zst`. Disabled makepkg's GCC LTO for compatibility with bundled SQLite and Rust's linker; the Cargo release profile retains its Rust optimization policy. Disabled an empty debug package because the release executable is stripped.

Verified the packaged executable's version and runtime linkage, packaged desktop entry, silent real-process integration, and the launcher's exact Omarchy command routing after extraction to a temporary directory. Removing that temporary directory leaves the system installation untouched. Dependency checks were skipped during the local makepkg run because the required build/runtime tools were already present; package metadata declares the runtime and build dependencies.

## Remaining environmental validation

- The actual collection location has not been supplied, so real-collection compatibility is not yet verified.
- Audible output and live Omarchy media-key/theme/launcher observation remain target-desktop checks. The tests validate MPRIS and launcher routing in isolation; they do not claim to have heard audio or operated the user's desktop.
- The package was built and verified through isolated extraction, not installed into the user's system with pacman. No system configuration was changed.
- GitHub Actions is configured but has not been run remotely; local checks passed. Commits and the prototype archive branch have not been pushed.

# Issue #2 verification

Implemented [Album artists column membership](https://github.com/thokem74/omusic/issues/2). The column, its navigation, and the library count use resolved album display credits. Search and valid browsing contexts retain track-only contributors and their complete Appears on albums. Fresh or invalid browsing contexts fall back to an album artist.

The session regression covers compilations, guests, an artist with both album and track contributions, shared inferred credits, Various Artists fallbacks, conflicting credits, explicit contributors, combined credits, and source-file preservation. The terminal smoke fixture uses an album artist that sorts after its track contributors, checks initial album-artist selection, excludes track-only artists from the column, opens a contributor through search, retains the complete album and contribution marker across redraws, and returns to album-only navigation.

The targeted tests failed before their respective changes. Final formatting, all-target compilation, Clippy with warnings denied, and documentation generation with warnings denied passed. The full workspace suite passed once after the final code changes: eleven session tests and two process integration tests, with documentation-test discovery retained. Process tests ran outside the restricted sandbox to permit an isolated D-Bus server and pseudo-terminal.

Independent Standards and Spec reviews compared the working changes with starting commit `3d2436724f69cfc15bb054ea67e24e6967bd3d23`. The Spec review identified the initial-selection edge; a failing terminal regression reproduced it before the fix. Follow-up reviews reported zero remaining findings on either axis.

Validation uses generated MP3 fixtures and audio-free playback. The real-collection and target-desktop limitations above still apply. The Arch package has not been rebuilt for this update.

# Issue #3 verification

Implemented [responsive album browsing](https://github.com/thokem74/omusic/issues/3) by replacing nested full-collection track lookups in Appears on with one contributor pass and one ordered album pass. Album identity deduplicates contributions without changing display order. Navigation now performs its final browsing synchronization once rather than twice within a keypress. Persistence and public browsing results are unchanged.

## Release latency measurement

Ran the optional terminal harness on the reference machine (Intel Core i7-8700 at 3.20 GHz, x86_64 Linux) using the pinned Rust toolchain and `cargo build --release --locked`. Both measurements used the same fixture and harness: isolated SQLite snapshots, D-Bus, a 120-column terminal, stopped audio-free playback, an empty queue, and completed startup scanning. Synthetic collections have 15 tracks per album and up to 100 artist credits. Timings measure sending a scroll key followed by Help until the Help heading appears.

| Tracks | Albums | Before: five responses (ms) | After: five responses (ms) |
| --- | --- | --- | --- |
| 1,000 | 67 | 12.6, 14.6, 12.6, 12.6, 23.0 | 2.1, 2.1, 2.1, 2.1, 2.1 |
| 3,000 | 200 | 112.6, 141.8, 144.1, 142.1, 112.8 | 4.2, 4.2, 4.2, 4.2, 4.3 |
| 10,834 | 723 | 1457.1, 2041.6, 2171.9, 1968.0, 1989.2 | 8.4, 8.3, 10.6, 8.5, 8.4 |

The harness failed the 200 ms budget before the fix and passed afterward at every size. It samples terminal output every 2 ms, so results near that resolution should not be read as precise sub-millisecond measurements. The optional timing check is separate from the default correctness suite; README documents its command.

The added session regression checks owned albums before Appears on, ordered and unique contribution membership, multiple explicit contributors, full album contents, unchanged source files, and removal of stale memberships after rescanning. Existing terminal checks cover contributor search, complete albums, highlighting, and album-only navigation.

Final formatting, all-target compilation, Clippy with warnings denied, and documentation generation with warnings denied passed. The full workspace suite passed once after the final code changes: twelve session tests, two process integration tests, and documentation-test discovery. Independent Standards and Spec reviews compared the working changes with starting commit `d3b2d26997252f7618bb0ab3a025dcb9bd200d53`; both reported zero findings.

## Follow-up opportunities

Repeated artist/query construction during redraws, formatting off-screen search results, full-session serialization on browsing and position updates, and desktop state publication after browsing-only keys remain follow-up profiling candidates. Their individual latency contributions have not been established by these measurements. This update changes no save timing, scan policy, search semantics, or database architecture.

Measurements use synthetic cached metadata rather than the user's collection. Audible output, target-desktop integration, and package rebuilding were not part of this performance check.

# Issue #4 verification

Implemented [separate album mode and explicit queue playback](https://github.com/thokem74/omusic/issues/4). Album playback now has its own current track and follows collection order across discs, albums, and album artists without adding queue entries. Queue playback begins only through explicit queue selection, retains finished entries, accepts additions during playback, and returns to the current browser selection on completion, clearing, or removal of its final active entry. Browser and search playback preserve the explicit queue. Shuffle and repeat-queue affect only queue mode; repeat-track affects either mode.

The session regressions use generated MP3s and scratch SQLite storage through the approved command/event/state interface. New scenarios reproduced queue clearing stopping album playback, missing collection traversal, missing browser-selection fallback, final-entry removal stopping instead of returning, failure exhaustion returning to failed files, missing album-mode previous-track behavior, shuffle revisiting entries before the selected start, and lost shuffle history after reopening. Each failed before its corresponding implementation change and passed afterward. Coverage also includes all three browser-column return targets, appending during playback, retained-entry replay, queue editing/reordering, mode-specific repeat behavior, stopped restoration in both modes, saved position and volume, and shuffle continuation through two reopen/resume cycles.

The expanded real terminal harness verifies desktop playback availability with an empty queue, browser playback leaving the queue empty, Enter on an empty queue leaving playback unchanged, album/track append bindings without interruption, explicit queue activation, adding an album during queue playback, browser playback preserving the queue, mode-aware desktop shuffle state, clearing an active queue returning to album mode, clearing an empty queue preserving album playback, and restored album metadata/resume without queue entries. The delayed-mpv-event regression remains in the process suite. Checks use an isolated D-Bus session, a pseudo-terminal, temporary state, and audio-free mpv decoding.

Independent Standards and Spec reviews compared the changes with starting commit `04f0d90390dc24c05cc40a8ee82f8acec4507466`. A suggested shared collection-order iterator was adopted. The Spec review identified the shuffle-restoration edge; a failing session regression reproduced it before the fix. Follow-up reviews of implementation commit `d443007` reported no remaining actionable findings on either axis.

Final required checks passed under Rust 1.98.1: default formatting check, all-target compilation, Clippy with warnings denied, documentation generation with warnings denied, and the complete workspace suite. The full suite ran once after the final code changes: **21 session tests and two process integration tests**, with documentation-test discovery retained. Process tests ran outside the restricted sandbox to allow isolated D-Bus sockets and pseudo-terminals.

Validation uses generated fixtures and audio-free playback. The real-collection, audible-output, live Omarchy desktop, and package installation limitations above remain. The Arch package was not rebuilt for this update; the implementation has not been pushed or run in remote CI.
