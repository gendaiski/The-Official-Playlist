# Project handoff and evidence

This is a curated preservation of material available in this chat, not a raw
transcript and not a complete backup of the user's PC or other chats.

## Instruction priority

1. The original Official Playlist HTML application is the user's priority.
2. Preserve LibreTime's original interface, Docker backend, PostgreSQL/media
   persistence, real broadcasting and protected access. An earlier UI redesign
   request was superseded by this later instruction.
3. Use codex branches and PRs for source changes; preserve existing local edits.
4. Keep credentials and runtime data out of Git. This destination repository is public.
5. Do not invent playlist data, successful tests or live availability.

## Source provenance

- LibreTime upstream: https://github.com/libretime/libretime
- Pinned upstream commit: `f429339bfc6ef13e125f1251bddf9e32bb822231` (4.5.0).
- Saved evaluation patch: private `gendaiski/Project-Atlas`, branch
  `codex/native-applications-handoff`, `handoffs/native-applications/patches/libretime.patch`.
- Original Atlas handoff commit: `aba33938ed752dba4595460423ea19f229185b79`.
- Diagnostics origin: https://github.com/gendaiski/Project-Atlas/pull/44
  at commit `7ad854a587ad128a25d8111166d34a38ea91ffa7`.
- Only LibreTime and the project-specific diagnostic code were copied from that
  handoff; unrelated private applications/transcripts were not copied.

The original handoff's 46 files passed its SHA256SUMS check in the October 29 task.
On this preservation task the pinned upstream source was checked out again and the
saved LibreTime patch passed `git apply --check` before application. The `libretime/`
directory contains the recovered source plus evaluation files; it excludes nested
Git history and runtime state. The original patch screenshots show historical
evaluation UI, not the current station.

All 1,790 recovered source/evaluation files were compared byte-for-byte against
the pinned checkout plus patch. `LIBRETIME-SHA256SUMS` records this snapshot.
Upstream development examples, audio test fixtures and migration SQL are included;
they are not the user's media library, live credentials or database backup.
Pre-existing upstream whitespace and Markdown underline warnings are retained
to preserve the exact source. New project documentation/diagnostics pass diff checks.

## Historical observations (not current health)

October 20–21 handoff: original admin login, three generated test-tone imports,
analysis, playlists, scheduling and decoded non-silent MP3 were previously checked
in a local evaluation. The scheduled demonstration show was time-limited.

October 29 cloud task: protected station root returned 503 then 502; `/login` and
`/main` returned 502 with no audio. The approved network execution path could reach
the gateway, but no Windows remote-management connection was available. These
responses do not locate the fault or prove Docker was down. No live changes were made.

The saved Compose stack declares ten services and named PostgreSQL/media volumes.
That is source evidence only. Mount presence does not prove backup validity,
shared-volume identity, correct existing data or restart persistence.

The weekly library scan never completed in this chat. The reported Dropbox hash
file last-modified date was August 22, 2026; its contents were not fetched. At the
October handoff that represented roughly two months of additions, not a current
measurement. No CSV, new-track count, BPM distribution or artist report was produced.

## Public/private boundary

The user's private station hostname and Windows path are intentionally omitted
from this public source copy. Supply them locally when using the PC prompt or
diagnostics. Do not commit `.env`, private config, database backups, audio or sessions.
Keep the existing station protected. A public repository does not authorize making
the broadcasting service public or removing its authentication.

No automatic weekly retry or recurring schedule was established in this chat.
Do not describe an intended Friday retry as an installed automation.
