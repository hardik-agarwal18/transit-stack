# Maglev integration (Phase 2)

Do not start Maglev until Vehicle Positions is accepting driver reports and its GTFS-RT feed is verified.

Maglev's current configuration supports:
- a static GTFS ZIP via `gtfs-static-feed.url`;
- realtime sources via `gtfs-rt-feeds[].vehicle-positions-url` and optionally `trip-updates-url`;
- an independent SQLite database via `data-path`.

Use the current upstream `config.example.json` / `config.docker.example.json` as the base, then point the static GTFS URL to the Dhanbad demo ZIP and the Vehicle Positions URLs to:

- `http://localhost:8081/gtfs-rt/vehicle-positions`
- `http://localhost:8081/gtfs-rt/trip-updates`

If Maglev runs in Docker, `localhost` means the Maglev container itself. On Docker Desktop for Windows, use `host.docker.internal` for a host-run Vehicle Positions server, and mount the GTFS ZIP inside the container. Do not point a container config at a Windows host path that the container cannot see.

Use a unique development API key. Do not reuse the example key in any shared or production environment.

Upstream docs: https://github.com/OneBusAway/maglev
