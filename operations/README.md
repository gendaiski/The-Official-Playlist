# Read-only LibreTime checks

Run on the actual Docker host after confirming its Compose project and overrides:

```sh
python libretime_check.py --url https://YOUR-PROTECTED-STATION --workspace /path/to/existing/libretime
```

The workspace argument is the existing checkout containing `evaluation/compose.yml`
and its private `.env`. On Windows use `py` and the actual Windows path. The script
does not print environment/configuration contents or response bodies. It does not
install, restart, upload, schedule, generate credentials or change station state.

Requires Python 3, Docker CLI for optional host inspection, and FFmpeg for actual
MP3 decoding. HTTPS certificate verification remains enabled. Redirects fail rather
than silently leaving the protected origin. A sample above −60 dBFS is treated as
non-silent; short audio sampling does not prove continuous broadcasting.

Success means a login form was reachable, sampled MP3 decoded, expected services
were running and selected data mounts existed. It does not establish admin
authentication, human listening, backup restore, shared-volume identity, restart
persistence, scheduling correctness or an FM transmitter output.

Do not run `evaluation/setup.py` as a diagnostic: it rewrites config and defaults
to local URLs when overrides are absent. `configure-station.py` changes state.
Never run `docker compose down -v` on the station. Do not publish raw Docker
inspection, rendered Compose config or unsanitized logs, which can contain secrets.

Tests from repository root:

```sh
python3 -m unittest discover -s operations -v
```
