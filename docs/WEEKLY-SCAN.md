# Weekly library scan requirements

Recorded from the user's handoff in this chat. This document is not the unavailable
verbatim `docs/original-task-prompt.md`; retrieve that file before implementing or
running the original workflow. It overrides condensed notes on conflict.

## Prerequisites and stop rules

Use Ahmed's already-signed-in browser sessions: SoundCloud `gendaiskii`, Spotify
`gendaiski`. Browser control must permit page JavaScript, resource/hydration reads,
fetch interception, real wheel events and keeping the tab awake. Dropbox read/write
is required. Never ask for, store or work around credentials.

If browser/Dropbox access is missing, or either service shows a login/signup block,
stop and state exactly what is unavailable and that the scan retries next Friday.
This is a workflow rule, not evidence that an automatic schedule exists.

Only identify and analyse NEW tracks. Never re-analyse the full library. If the
validated diff is empty, reply exactly `nothing new this week` and stop.

## Sources

SoundCloud Likes plus sets `selection` and `strings-attached-3`.

Spotify playlists:

| Playlist | ID |
| --- | --- |
| Organic House | 1svv4UgdJzzGh9eMT0sBKC |
| Chica Chica | 3eSenGicwfzXxxzlo4xADB |
| Swing Chain | 4rX7WOBfs42S1rLVsEyyHj |
| Ethno | 31STJUVb38qD95gQ04iL6x |
| Triphop | 2cxMADKBoCBOhm5JttB8jS |

Also include Spotify Liked Songs.

SoundCloud: from its signed-in tab, obtain client_id from resource URLs and user ID
from `window.__sc_hydration`'s `meUser`. API-v2 likes use limit 200 and next_href;
handle track/playlist entries. Resolve sets, then hydrate bare track IDs in batches
of 50 rather than trusting only the initially hydrated subset.

Spotify: use the web player's POST pathfinder v2 query, not api.spotify.com. Capture
the app's request headers by patching fetch and navigating from its sidebar. The
handoff's fetchPlaylistContents persisted-query SHA was
`e4b2953f160e58e38ac025d79b5a9b3aceee5c4c716598e9830bfceb69faff5f`;
page by offset with limit 100. Recapture the actual app request if internals change.
Liked Songs uses DOM tracklist rows and real wheel events until no more tracks
are discovered; programmatic scrollTo does not drive its virtual list reliably.

## Canonical IDs and validation

- SoundCloud: `S:` plus permalink with `https://soundcloud.com/` removed, trailing
  slash removed and the path lowercased. Remove permalink query strings. The `S:`
  platform prefix stays uppercase as shown.
- Spotify: `P:` plus track ID extracted from `/track/` or `spotify:track:`.
- Hash: first 10 characters of lowercase hexadecimal SHA-256 of the canonical string.
- Read the existing Dropbox `known-ids.txt` before trusting any diff.
- Hash 3–5 tracks Ahmed definitely already owns and confirm each hash exists in
  that file. If the check fails, stop; do not label the entire library new.

Original helper `scripts/hash_ids.py` was described but not available for copying.
Do not present a newly written implementation as the verified original helper.

## NEW SoundCloud audio only

Select progressive transcoding, resolve its authorized URL, fetch approximately
the first 900000 bytes, decode to mono, and downsample the first 60 seconds to
approximately 22050 Hz. Use the original `scripts/analysis.js` in four Web Workers.
Keep the foreground tab awake with a silent AudioContext oscillator (gain 1e-7).
Process large batches in chunks and checkpoint results.

Tempo requires parabolic interpolation of the autocorrelation peak. Report one
decimal and fold to 70–180 BPM. If interpolation changes raw tempo by more than
3 BPM, retain raw tempo with lower confidence. Repeated coarse BPM values indicate
a broken detector and must be fixed before filing.

Key: FFT 4096, hop 2048, Shaath profiles over 12 rotations. Keep `~` prefixes for
provisional keys. Reference code reportedly ignored spectral peaks below 2% of
frame maximum; this was an implementation choice, not an original-spec requirement.
The reference code passed synthetic tests but real-audio validation was unproven.
Spot-check familiar Cafe De Anatolia or DJ SHAN material before trusting a batch.

For more than 20 tracks, any single detected key above 25% fails the key sanity
gate: report it and leave Key blank. BPM values must not collapse to a handful of
repeated numbers. Spotify tracks receive no BPM/key; leave those fields blank.

Original `scripts/analysis.js` and `tests/test_analysis.js` are missing. The stated
self-test was `node tests/test_analysis.js`. No such test was run in this repo copy.

## Outputs and update ordering

CSV columns, exactly 15 and in this order:

```text
Platform, Source, Track, Artist, Duration, Seconds, Genre tag, Album, Date, Track URL, Artist URL, BPM, Key, Tempo conf, Key conf
```

1. Deliver `New tracks YYYY-MM-DD.csv`.
2. Save the same CSV to Dropbox as `new-tracks-YYYY-MM-DD.csv` under
   `/Wireframes/The Official Playlist/Spotify Workflows/Weekly Scan/`.
3. Only after CSV save and sanity gates succeed: back up `known-ids.txt` as
   `known-ids.backup-YYYY-MM-DD.txt`, merge unique new hashes, sort and rewrite it.
   Verify new line count equals old unique count plus unique new hashes with no
   duplicates. Where overwrite is unavailable, save a new file, verify, then rename.
4. Commit the CSV and a dated run log under `runs/`; record deviations from handoff.

Report counts per source, BPM range/median, notable artists/labels, failures, and
whether additions sit outside the approximately 107 BPM organic-house centre.
The planned music lines are The Final Ravesion, Sufi Principles, Serabit, Ethnic
House, Mafkat and Afri Nuba. Historical favourites include Cafe De Anatolia, DJ SHAN,
Alt Orient and Valeron, with Anatolian/Levantine emphasis.

At the October handoff, known-ids was reportedly last changed August 22, 2026,
about two months earlier. This was reported metadata, not a verified current date.
Mention that historical gap and that the dashboard is out of date. Do not invent
new tracks, audio, analysis results, file saves or scan success.
