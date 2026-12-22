# Native installation verification — 20 October 2026

- Original upstream release: LibreTime 4.5.0, commit `f429339bfc6ef13e125f1251bddf9e32bb822231`.
- All 10 services running; API, PostgreSQL and RabbitMQ health checks healthy.
- Database migrations completed without error.
- Original admin login passed in Chromium at `http://localhost:18080/login`; initial default password replaced.
- Three synthesized MP3s uploaded using `/rest/media`; analyzer completed and original track library displayed their titles and artist metadata.
- Original playlist endpoints created/saved the three-track playlist.
- Original calendar form created a one-hour show.
- Original show builder scheduled repeated playlist content into that show and notified playout.
- Icecast `/main` returned a real stereo 44.1 kHz MP3 stream and current track metadata. FFmpeg decoded three seconds of non-silent audio: mean volume −15.3 dB, maximum −12.2 dB.
- Original dashboard, library and calendar screenshots saved in `evaluation/evidence/`.
- Hostname mismatch initially caused LibreTime's CORS guard to reject login. Using the configured `localhost` origin resolved it; CORS protection was retained.
- Host-injected proxy variables initially intercepted internal service requests. Explicit internal `NO_PROXY` names restored native service communication.

Not claimed: exhaustive verification of podcast syndication, external live encoders, remote storage, every administrative feature, multi-user access controls or long-term on-air reliability. No permanent host, TLS domain, external encoder or owned GitHub destination has been configured. Source is provided for AGPL compliance; local secrets and audio/database state are excluded.
