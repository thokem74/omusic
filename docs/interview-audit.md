# Interview answer audit

## Playback modes follow-up — complete

This interview replaces the prior playback contract. The user explicitly confirmed final shared understanding and requested documentation updates without starting implementation. The earlier interview audit below remains a historical record.

| Round | Questions | User answer |
| --- | --- | --- |
| Playback modes, round 1 | Q1: entry timing | Originally: first `a` on an empty queue enters queue mode. Superseded by the latest clarification below. |
| Playback modes, round 1 | Q2: return target | Return to the currently selected album/track. Exact start semantics resolved in clarification Q1 below. |
| Playback modes, round 1 | Q3: retained entries | Yes: retain entries, explicit playback reactivates queue mode from that entry onward; highlight alone does not play. |
| Playback modes, round 1 | Q4: collection traversal | Yes: browser order, album artists, stop at collection end, avoid duplicate Appears on traversal. |
| Playback modes, round 1 | Q5: add scope | `a` adds the selected album in the albums column or selected track in the tracks column. |
| Playback modes, latest clarification | Queue activation and extension | Only `a` adds; explicitly playing a queue entry starts queue mode and follows subsequent entries. Adding during queue playback extends the queue. Adding alone does not activate queue mode. |
| Playback modes, latest clarification | Exit queue mode | Starting a track in the tracks column ends queue mode and continues normal album-mode playback. Queue completion returns to the current browser selection. |
| Playback modes, clarification | Q1: completion target | Yes: selected track if Tracks was last active, first track of selected album if Albums was last active; start at position zero. |
| Playback modes, clarification | Q2: queue retention | Yes: starting browser playback preserves all queue entries. |
| Playback modes, clarification | Q3: album/search playback | Yes: enter album mode, preserve queue, start album at its first track or search result at that track, then follow collection order. |
| Playback modes, clarification | Q4: shuffle/repeat scope | Yes: shuffle and repeat-queue only in queue mode; repeat-track in either mode. |
| Playback modes, clarification | Q5: queue editing | Yes: removing the final active entry or clearing during queue playback returns to album mode; queue editing during album mode leaves playback running. |
| Playback modes, clarification | Q6: Space and Enter | Yes: Space pauses/resumes the current mode, defaulting to album mode from the browser selection if nothing was started; Enter on a queue entry activates queue mode. |
| Playback modes, clarification | Q7: session restoration | Yes: remember mode, track, and position; reopen stopped and resume the remembered mode with Space. |
| Playback modes, final confirmation | Shared understanding and scope | Yes: complete behavior confirmed; update docs without starting implementation. |
| Playback modes, consistency clarification | Queue exhaustion | Queue completion returns to album mode, including when no playable queue entries remain after failures. |
| Playback modes, consistency clarification | Album artists target | With Album artists active, start the first track of the selected album artist's first album. |
| Playback modes, consistency clarification | Toolchain status | Update the stale pending-release statement to the existing pinned release, Rust 1.98.1. |

The complete agreed contract and acceptance criteria are captured in [design.md](design.md#playback-modes). The glossary defines both playback modes and the expanded session. The user subsequently requested implementation of issue #4; implementation validation belongs in [verification.md](verification.md). The original issue #1 describes the previous contract.

The user approved reuse of the application-session command/event/state interface as the primary test seam and the existing terminal/process harness for supplementary integration checks. The complete specification is published as [issue #4](https://github.com/thokem74/omusic/issues/4), labelled `ready-for-agent`; publication did not start implementation.

Scope: reconcile every question already asked in this conversation with the user's answers and the saved design. This checks design agreement, not implementation or runtime behavior.

## Result

All original 37 questions have answers: 26 in the original interview, six in the album-credit follow-up, three in the Rust tooling follow-up, and two in the Album artists column follow-up. The playback-mode follow-up above also has explicit answers and final shared-understanding confirmation. No previously asked design question remains unanswered.

The question numbers overlap across interviews. The groups below identify which interview each number belongs to.

| Interview | Questions | Topics | User answer |
| --- | --- | --- | --- |
| Original | Q1–Q2 | Album-first browsing; Omarchy integration | Yes to each |
| Original | Q3 | Playback after closing the TUI | Explicitly changed the recommendation: closing stops playback |
| Original | Q4 | Read-only local collection scope | Yes |
| Original | Q5–Q9 | Tag fallback; album/queue actions; session restore; navigation; playback controls | Yes to all |
| Original | Q10–Q15 | Collection roots; scanning; search; restored playback position; errors; queue editing | Yes to all |
| Original | Q16–Q22 | Album grouping; duplicate files; shuffle; single session; theme/layout; architecture; installation target | Yes to all |
| Original | Q23–Q26 | Separate editions; unavailable roots; previous/clear behavior; final shared understanding and fixture verification | Yes to all |
| Album credits | Q1–Q3 | Keep albums intact; display track credits; Appears on navigation | Yes to all |
| Album credits | Q4–Q6 | Missing album artist; conflicting album artists; explicit contributors versus combined credit strings | Yes to all when these questions were repeated after the tooling discussion |
| Rust tooling | Q7–Q9 | Default formatting; local/CI check gates; pinned stable toolchain | Yes to all |
| Album artists column | Q1–Q2 | Keep track-only artists searchable with Appears on browsing while excluding them from the column; rename the column Album artists | Yes to all |

The album-credit Q4–Q6 answers were not inferred from the earlier tooling answer. They were explicitly requested again and subsequently answered.

## Saved decisions

- [Design and acceptance criteria](design.md): current agreed behavior, including the replacement playback-mode contract.
- [Glossary](../GLOSSARY.md): agreed music, album-credit, and session vocabulary.
- [Rust development policy](development.md): official style/naming references and agreed tooling rules.
- [Architecture decision](adr/0001-application-owned-playback-session.md): playback ownership and lifecycle rationale.
- [Agent instructions](../AGENTS.md): requires reading the development policy for Rust implementation, review, tooling, or CI work.

## Remaining work, not unanswered questions

- The actual music collection path has not been supplied. Configurable roots and generated MP3 fixtures allow implementation to proceed; real-collection verification remains pending.
- Rust 1.98.1 is already pinned in `rust-toolchain.toml`, with rustfmt and Clippy; see [README](../README.md#build-and-run).
- At the time of the interview audit, code, toolchain configuration, CI, packaging, and runtime verification had not been performed. Subsequent implementation verification is recorded in [verification.md](verification.md); interview agreement alone is not evidence of working software.

No additional user approval question is introduced by this audit. Revisit consequential new trade-offs if they arise during implementation.
