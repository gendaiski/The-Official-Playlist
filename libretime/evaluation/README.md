# LibreTime native evaluation

This installs the original **LibreTime 4.5.0** release and its original PHP/Zend interface, Python API/worker/analyzer, PostgreSQL, RabbitMQ, Liquidsoap and Icecast services. It is not a recreated dashboard or simulated backend.

## Start on a Docker host

```sh
python3 evaluation/setup.py
docker compose --env-file evaluation/.env -f evaluation/compose.yml run --rm api libretime-api migrate
docker compose --env-file evaluation/.env -f evaluation/compose.yml up -d
python3 evaluation/configure-station.py
```

Open **http://localhost:18080/login**, use username `admin` and the generated `DEMO_ADMIN_PASSWORD` in the private `evaluation/.env` file. The hostname must match `general.public_url`; do not substitute 127.0.0.1 in the browser unless you regenerate configuration with that public URL.

For a different host URL, set `LIBRETIME_PUBLIC_URL` when running `evaluation/setup.py`, and restart the services. The compose ports deliberately bind to loopback. Do not expose the installation until TLS, access controls, backups and a durable host are configured.

`evaluation/.env` and `evaluation/private/` contain local credentials and state; both are ignored by Git and excluded from the source archive. Never publish them. Existing secrets are retained when setup.py is rerun.

## How to evaluate the original interface

1. **Dashboard → Tracks**: inspect the uploaded audio, metadata and preview.
2. **Playlists**: open “Radio Lab — Three-track demonstration” to see the three generated test tones.
3. **Calendar**: inspect “Radio Lab — First scheduled broadcast”. The test instance lasts one hour from its creation time; it will naturally finish.
4. **Dashboard → Scheduled Shows**: edit the upcoming track order with the original show builder.
5. **Settings → Status / Streams**: inspect backend services and the MP3 output.
6. **Analytics → Playout History**: inspect actual played tracks once the scheduled show is running.

The local test media are quiet synthesized tones, not a music catalogue. Audio generation does not use third-party recordings. The example data exist in this host's persistent Docker volumes and are not included in the source archive. On another machine, upload your own audio and create a show through the original interface.

Direct local Icecast stream: **http://localhost:18000/main**. The original public station page is **http://localhost:18080/**. The `Listen` widget uses this local stream URL. Set `LIBRETIME_STREAM_URL` during setup for a different streaming endpoint.

## VFS-only adaptation on this evaluation machine

The selected Docker host uses the `vfs` storage driver, which inflated official layered images beyond available disk space. `flatten-images.py` exports the original application filesystem, imports it as a local image and verifies its runtime configuration, preserving the original release code. `compose.vfs.yml` selects those clearly named local images. Original image IDs/digests are recorded privately in `private/image-provenance.json`.

Only for this environment:

```sh
python3 evaluation/flatten-images.py
docker compose --env-file evaluation/.env -f evaluation/compose.yml -f evaluation/compose.vfs.yml up -d
```

Normal overlay-based Docker hosts should use the official images in `compose.yml`, without flattening. `NO_PROXY` covers internal service names so local API calls do not go through a host-injected external proxy.

## Status (Codex, 2026-10-20)

All ten services running; PostgreSQL, RabbitMQ and API health checks healthy. Database migrations completed. Original admin login checked in Chromium; default password replaced. Three test tracks uploaded through LibreTime's native endpoint and analyzed. Playlist creation and calendar show creation checked through the original application's endpoints/UI. See `VERIFICATION.md` for playout results and limitations.

No permanent hosted deployment or GitHub PR exists yet. A separate owned repository and durable Docker/VPS host are needed; no upstream branch or unrelated repository was changed.

## Source and licence

LibreTime is AGPL-3.0. All upstream licences/notices remain intact. This evaluation adds configuration and documentation, not product UI changes. Any hosted/distributed version must offer its complete corresponding source, including modifications. The supplied source archive includes the upstream tracked tree and these evaluation files; secrets and station data are excluded. Official release source and build instructions remain in the repository.

The original release includes legacy dependencies and legacy password hashing. This is a local functional evaluation, not a claim of production security certification or exhaustive testing of every radio-management feature.
