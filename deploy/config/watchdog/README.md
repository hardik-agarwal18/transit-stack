# Watchdog integration (Phase 3)

Watchdog is intentionally not included in the initial root Compose file. It ships its own Compose stack with Watchdog, Prometheus, Alertmanager, Grafana and (in current versions) optional investigation storage.

Once Maglev is running, configure the Watchdog `config.json` against the local Maglev base URL and the static / realtime GTFS sources. Then run the upstream Watchdog Compose project from `upstream/watchdog` as documented upstream.

Avoid blindly launching it alongside other stacks without checking port conflicts: the upstream defaults include 4000, 9090, 9093 and 3000. Maglev also defaults to 4000, so change one service's port before running both together.

Upstream docs: https://github.com/OneBusAway/watchdog
