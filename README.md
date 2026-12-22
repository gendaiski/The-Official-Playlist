# The Official Playlist

Source and operational handoff for Ahmed El Gendy's Official Playlist project.

**The original Official Playlist HTML application is the highest-priority missing
asset.** It was reported to be in another chat called “Fish Code Design System”.
That chat's contents were not available here. Nothing in this repository is a
replacement for that HTML. See [missing assets](docs/MISSING-ASSETS.md).

## Contents

| Material | Location | Status |
| --- | --- | --- |
| Original Official Playlist HTML system | Not recovered | User's priority; do not substitute a new dashboard |
| LibreTime 4.5.0 source and saved evaluation changes | [libretime/](libretime/) | Recovered pinned source; live Windows changes may differ |
| Protected-host diagnostics | [operations/](operations/) | Six tests passed; no live operation established |
| Weekly scan requirements | [docs/WEEKLY-SCAN.md](docs/WEEKLY-SCAN.md) | Recorded from this chat; original reference scripts unavailable |
| PC takeover prompt | [docs/PC-TAKEOVER-PROMPT.txt](docs/PC-TAKEOVER-PROMPT.txt) | Copy into Codex on the actual Windows Docker host |
| Systems and available links | [docs/SYSTEMS.md](docs/SYSTEMS.md) | Historical inventory, not a current health report |
| Evidence, provenance and limitations | [docs/HANDOFF.md](docs/HANDOFF.md) | Read before installation or deployment |

No successful library scan, music-library backup, live deployment, current admin
login, or persistence test is claimed. No user music library, live database, runtime
credentials, private station addresses or other private applications are included.
Upstream audio test fixtures and migration SQL remain part of the source.

Preserve LibreTime's original interface and Docker backend. The later instruction
to preserve the original UI superseded the earlier redesign request. First obtain
the Official Playlist HTML, then establish the integration requirements from its
actual code and data.

## Verification

```sh
python3 -m unittest discover -s operations -v
```

FFmpeg is required for the real MP3/silence decoder test. These tests validate the
checker, not the live broadcast. See [operations/README.md](operations/README.md).

LibreTime is AGPL-3.0; its original licences and notices are retained under
[libretime/](libretime/). Hosted/distributed modified builds need corresponding
source and build instructions. Built-in upstream development examples are source
templates, not the user's live credentials. Never use development defaults publicly.
