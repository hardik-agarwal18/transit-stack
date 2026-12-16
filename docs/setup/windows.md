# Windows setup — first end-to-end run

This setup intentionally starts only the first vertical slice. It does not claim that Maglev, Watchdog and Maglev Validator are already wired into one Compose stack.

## Prerequisites

- Git for Windows
- Docker Desktop with Docker Compose v2, Linux containers enabled
- Go version matching `upstream/vehicle-positions/go.mod`
- Android Studio and Android SDK (for the driver APK)
- Android SDK Platform Tools (`adb`)
- Python 3 (optional, only needed to regenerate the demo GTFS ZIP)

## 1. Create the GitHub repository

Create an empty GitHub repository named `transit-stack`. Extract this starter archive into a local folder named `transit-stack`.

From PowerShell in that folder:

```powershell
git init -b main
git add .
git commit -m "chore: initialize transit stack scaffold"
git remote add origin https://github.com/YOUR_USERNAME/transit-stack.git
```

Then add the upstream repositories:

```powershell
.\scripts\windows\add-upstream-submodules.ps1
git add .gitmodules upstream
git commit -m "chore: add OneBusAway services as submodules"
git push -u origin main
```

For future clones use:

```powershell
git clone --recurse-submodules https://github.com/YOUR_USERNAME/transit-stack.git
```

If a clone is already present but submodules are empty:

```powershell
git submodule update --init --recursive
```

## 2. Prepare local environment

```powershell
Copy-Item .env.example .env
notepad .env
```

Change `VP_DB_PASSWORD` to a local development password. The sample password is not for production.

## 3. Start PostgreSQL

```powershell
.\scripts\windows\start-postgres.ps1
```

Inspect it:

```powershell
docker compose --project-directory . -f deploy/compose/compose.dev.yaml ps
```

The host port is 5433 so it is less likely to conflict with an existing PostgreSQL installation.

## 4. Start Vehicle Positions from source

Open a new PowerShell terminal in the repository root:

```powershell
.\scripts\windows\run-vehicle-positions.ps1 -AdminPassword "choose-a-local-password-123"
```

Use the same bootstrap admin email/password on later starts against the same persistent database. The bootstrap account is created only on the first boot of an empty database. If you change the password parameter later, it does not reset an existing account.

The script generates a fresh JWT signing secret for that process, sets `GTFS_STATIC_URL` to the demo GTFS ZIP, and runs `go run .` inside the Vehicle Positions submodule.

Check health in another terminal:

```powershell
Invoke-RestMethod http://localhost:8081/health
```

Open the admin UI:

`http://localhost:8081/admin`

## 5. Create a driver and vehicle

Use the Vehicle Positions admin UI at `/admin` to create a driver user and a vehicle, then assign the vehicle to the driver. Alternatively, follow the exact request payloads in the upstream `docs/android-smoke-test.md`.

The API smoke-test sequence is documented upstream here:

`https://github.com/OneBusAway/vehicle-positions/blob/main/docs/android-smoke-test.md`

Do not assume example IDs; use the numeric driver ID returned by the API when creating the assignment.

After the admin account is created, you can automate the driver/vehicle/assignment setup with the helper script (run it once on a fresh test database):

```powershell
.\scripts\windows\create-demo-driver.ps1 -AdminEmail 'admin@transit-stack.local' -AdminPassword 'your-bootstrap-password'
```

The default demo driver is `driver@transit-stack.local` and the script uses a demo-only password configured in its parameters. Change that password for your own local tests. The script uses the upstream API request shapes documented in the Vehicle Positions Android smoke test.

## 6. Build the Android debug APK

```powershell
.\scripts\windows\build-driver-apk.ps1
```

Install it:

```powershell
adb devices
adb install -r upstream/vehicle-positions/android/app/build/outputs/apk/debug/app-debug.apk
```

## 7. Connect a physical Android phone over USB

Enable Developer options and USB debugging, approve the computer prompt, then run:

```powershell
.\scripts\windows\connect-android-usb.ps1
```

In the app's server URL field enter:

`http://localhost:8081`

The USB reverse tunnel forwards the phone's localhost port to the Windows host. Re-run the script after unplugging/restarting the phone.

For an emulator use `http://10.0.2.2:8081` instead. The upstream debug network policy allows HTTP to these loopback/emulator addresses; do not use plain HTTP to a LAN IP or in a release build.

## 8. Test a location feed

Start a trip in the app and grant the requested location permissions. Then in a second PowerShell terminal:

```powershell
.\scripts\windows\show-vehicle-feed.ps1
```

Or:

```powershell
Invoke-RestMethod "http://localhost:8081/gtfs-rt/vehicle-positions?format=json" | ConvertTo-Json -Depth 30
```

The live feed only contains active, fresh vehicle positions. A bus may not appear until the driver starts a trip and a valid location report is received.

## 9. Stop the database

Stop Vehicle Positions with Ctrl+C in its terminal, then:

```powershell
.\scripts\windows\stop-postgres.ps1
```

To delete the local database volume too (destructive):

```powershell
.\scripts\windows\stop-postgres.ps1 -RemoveVolume
```

## Troubleshooting

- Missing route list: confirm `GTFS_STATIC_URL` points to the ZIP, then restart Vehicle Positions. Routes without trips with `shape_id` are omitted from the driver's catalog.
- Empty realtime feed: start a trip, wait for a GPS fix and ensure its timestamp is fresh. The server excludes stale positions.
- DB connection error: check Compose status, `.env` DB values and port 5433.
- Phone cannot connect: run `adb devices`, accept USB debugging and run `adb reverse tcp:8081 tcp:8081` again.
- HTTP rejected on phone: use the upstream debug build and `localhost` through USB reverse; for anything beyond local development use HTTPS.
- Existing admin password: the bootstrap variables only create an admin when the database has no admins. They do not reset credentials on every start.

## 10. Add Maglev (after the Vehicle Positions feed works)

Keep Vehicle Positions running. In another PowerShell terminal:

```powershell
.\scripts\windows\configure-maglev.ps1
.\scripts\windows\start-maglev.ps1
Invoke-RestMethod http://localhost:4000/healthz
```

The config generator creates a local-only config in `.local/maglev/`. The root `compose.maglev.yaml` builds Maglev from its submodule, mounts the demo GTFS ZIP at `/feeds`, points it to the host Vehicle Positions protobuf endpoints through `host.docker.internal`, and persists Maglev's SQLite database in a named Docker volume. It binds the published API to `127.0.0.1`.

Stop Maglev with:

```powershell
.\scripts\windows\stop-maglev.ps1
```

The local development API key is `transit-stack-local-dev-key`. It is deliberately not a production secret. Do not expose the development stack publicly.

## 11. Developer diagnostics

Maglev Validator can be run separately from `upstream/maglev-validator`:

```powershell
cd upstream/maglev-validator
pnpm install
pnpm run dev
```

Open `http://localhost:5173`. Use it to inspect the Vehicle Positions feeds and compare the Maglev API. The current Validator README lists Node.js 18+ and pnpm/npm as prerequisites.

## 12. Next stages

1. Validate the demo GTFS ZIP with a GTFS validator and replace synthetic routes/shapes before any real pilot.
2. Add Watchdog against the Maglev API and feeds. Run its own Compose stack only after checking port conflicts: its defaults include 4000, 9090, 9093 and 3000; Maglev uses 4000.
3. Add real operator and parent user experiences only after the transit-data pipeline is stable.
