# Dhanbad School Demo GTFS

This is a **synthetic development feed** for testing OneBusAway Vehicle Positions and the Android driver app. It does not describe Credo World School or any real school's routes, stops, bus assignments, or timetable.

## Contents

- 1 fictional agency: `DHANBAD_DEMO`
- 3 demo bus routes: Govindpur, Saraidhela, and Bank More
- 9 demo stops
- 9 trips (three per route)
- Weekday service from 2026-12-16 through 2027-12-31
- `shapes.txt` entries for every trip; the Vehicle Positions driver route catalog filters out routes whose trips do not have a shape
- `feed_info.txt`

Coordinates are approximate synthetic points around Dhanbad. Each demo shape is a simple straight-line connection between the sample stops, not a road-following route. Replace the stop coordinates and shape points with surveyed/verified road geometry before any real-world test.

## Files

- `dhanbad-school-demo-gtfs.zip` — GTFS ZIP; all `.txt` files are at the ZIP root.
- `build_gtfs.py` — generator used to create the ZIP. Edit the `routes` array, `run_starts`, and service dates to customize it.

## Use with Vehicle Positions on Windows PowerShell

1. Copy the ZIP into your `transit-stack` repository, for example:

   `transit-stack/data/demo-school/dhanbad-school-demo-gtfs.zip`

2. From `transit-stack/upstream/vehicle-positions`, set the absolute path:

   ```powershell
   $env:GTFS_STATIC_URL = (Resolve-Path "../../data/demo-school/dhanbad-school-demo-gtfs.zip").Path
   ```

3. Start the Vehicle Positions server from that repository directory. The server loads the static schedule at startup. If you change the ZIP, restart the server so it reloads the schedule.

## Before using real school data

Get the school's actual agency details, route names, stop coordinates, stop sequence, timetable, service days, and road-following route geometry. Confirm permission to use and publish the data. Do not put student names, guardian details, phone numbers, or other personal data in GTFS.
