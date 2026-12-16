# Transit Stack

A modular, self-hosted transit infrastructure integration built around OneBusAway services. The initial use case is an Android-first school-bus tracking demonstration using a fictional Dhanbad school GTFS feed.

> **Status:** Integration scaffold, not a finished product. The first runnable milestone is Vehicle Positions + PostgreSQL + the upstream Android driver app. Maglev, Watchdog and Maglev Validator are added as upstream submodules and integrated in later stages.

## Architecture

```text
Android driver app
       |
       | HTTPS / local debug loopback
       v
OneBusAway Vehicle Positions (Go)
       |                    |
       v                    v
   PostgreSQL        GTFS-Realtime VP/TU
                              |
                              v
                       OneBusAway Maglev
                              |
                              v
                      Transit REST API

Watchdog -> monitors OBA API / GTFS data / realtime feed health
Maglev Validator -> manual feed inspection and API comparison
```

For the first local run, PostgreSQL runs in Docker and Vehicle Positions runs from source on the host. That is deliberate: the GTFS ZIP stays available as a local file path, matching the upstream Android smoke-test guide.

## Repository layout

```text
transit-stack/
├── upstream/                    # initialized Git submodules
│   ├── vehicle-positions/
│   ├── maglev/
│   ├── watchdog/
│   └── maglev-validator/
├── data/
│   └── demo-school/
│       ├── dhanbad-school-demo-gtfs.zip
│       └── GTFS-README.md
├── tools/
│   └── gtfs-generator/
│       └── build_gtfs.py
├── deploy/
│   ├── compose/
│   │   └── compose.dev.yaml       # PostgreSQL for Phase 1
│   └── config/
│       ├── maglev/
│       └── watchdog/
├── compose.maglev.yaml           # Optional Maglev container (Phase 2)
├── scripts/windows/
├── docs/
│   ├── architecture/
│   ├── setup/
│   └── roadmap.md
├── apps/                          # planned Transit Stack-owned apps
└── services/                      # planned school-specific backend
```

## Quick start (Windows PowerShell)

1. Install Git, Docker Desktop, Go (matching the Vehicle Positions `go.mod`), Android Studio/SDK and Android Platform Tools.
2. Create an empty GitHub repository named `transit-stack`, extract this starter archive into a local `transit-stack` directory, then initialize and push it:

   ```powershell
   git init -b main
   git add .
   git commit -m "chore: initialize transit stack scaffold"
   git remote add origin https://github.com/YOUR_USERNAME/transit-stack.git
   .\scripts\windows\add-upstream-submodules.ps1
   git add .gitmodules upstream
   git commit -m "chore: add OneBusAway services as submodules"
   git push -u origin main
   ```

3. Configure and start PostgreSQL:

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   .\scripts\windows\start-postgres.ps1
   ```

4. Start Vehicle Positions with the demo feed. Supply an admin password of at least 8 characters. Use the same password on later starts against this persistent database because bootstrap credentials only create the first admin:

   ```powershell
   .\scripts\windows\run-vehicle-positions.ps1 -AdminPassword "choose-a-local-password-123"
   ```

5. Check health in another terminal:

   ```powershell
   Invoke-RestMethod http://localhost:8081/health
   ```

6. Build and install the driver APK:

   ```powershell
   .\scripts\windows\build-driver-apk.ps1
   adb install -r upstream/vehicle-positions/android/app/build/outputs/apk/debug/app-debug.apk
   ```

7. For a physical phone connected over USB:

   ```powershell
   .\scripts\windows\connect-android-usb.ps1
   ```

   Enter `http://localhost:8081` as the server URL in the debug app. For an Android emulator, use `http://10.0.2.2:8081`.

8. Start a trip in the driver app and check the feed:

   ```powershell
   .\scripts\windows\show-vehicle-feed.ps1
   ```

For the complete setup, account/vehicle assignment and troubleshooting instructions, read [`docs/setup/windows.md`](docs/setup/windows.md).

## Phase 2 — Start Maglev after Vehicle Positions works

Keep the Vehicle Positions server running. In a second PowerShell terminal:

```powershell
.\scripts\windows\configure-maglev.ps1
.\scripts\windows\start-maglev.ps1
Invoke-RestMethod http://localhost:4000/healthz
```

The helper creates a Docker-only Maglev config using the demo GTFS ZIP mounted at `/feeds` and the Vehicle Positions protobuf feeds through `host.docker.internal:8081`. Maglev has its own persistent SQLite volume. Its host port is bound to `127.0.0.1` only. The local API key is for development, not production.

Stop it with:

```powershell
.\scripts\windows\stop-maglev.ps1
```

Maglev's API comparator / GTFS-RT viewer can be run separately from `upstream/maglev-validator` with Node.js 18+ and pnpm (`pnpm install`, then `pnpm run dev`). Watchdog is a later monitoring stage; it ships its own Compose stack and its default port 4000 conflicts with Maglev, so adjust its published port before running both.

## Important boundaries

- The Dhanbad feed is synthetic development data; it does not represent Credo World School or any real school's routes.
- Replace demo coordinates, road geometry, schedules and route IDs with verified, permissioned data before a real pilot.
- Do not place student names, guardian phone numbers or individual student records in GTFS or GTFS-Realtime.
- Do not expose the development database or HTTP server to the public internet.
- Keep each upstream service's database and source repository independent.
- Maglev Validator is a developer/diagnostic tool, not a required production service.
- Watchdog ships its own monitoring Compose stack; its default ports overlap Maglev's default port 4000, so plan ports before running both.
- Do not assume TransitClock is required in the first version: first evaluate Vehicle Positions' own realtime output and optional prediction capability.

## Upstream projects

- [OneBusAway Vehicle Positions](https://github.com/OneBusAway/vehicle-positions)
- [OneBusAway Maglev](https://github.com/OneBusAway/maglev)
- [OneBusAway Watchdog](https://github.com/OneBusAway/watchdog)
- [OneBusAway Maglev Validator](https://github.com/OneBusAway/maglev-validator)

Each upstream repository has its own license and contribution history. Review the current licenses and notices before redistributing binaries or offering a hosted commercial service. This integration repository does not relicense upstream code.
