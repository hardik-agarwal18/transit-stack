# Architecture overview

## First working slice

Android driver app -> Vehicle Positions Go server -> PostgreSQL -> GTFS-Realtime Vehicle Positions feed.

For the first milestone, run PostgreSQL in Docker and run Vehicle Positions from source on the Windows host. This makes the local GTFS ZIP path available to the Go process without copying it into a container image.

## Subsequent integration

Vehicle Positions -> GTFS-Realtime VP/TU feeds -> Maglev + static GTFS -> OneBusAway-compatible REST API.

Watchdog monitors the OBA API and static/realtime feeds. Maglev Validator is a developer tool for inspecting feeds and comparing API results; it is not a production runtime dependency.

## Service boundaries

- Vehicle Positions owns driver authentication, location ingest, vehicle/trip state and its PostgreSQL schema.
- Maglev owns its transit import/API and its own SQLite data path.
- Watchdog owns monitoring and its own configuration/storage.
- Maglev Validator is used for debugging/validation.
- Transit Stack owns orchestration, demo data, scripts, integration config and future school-specific applications.

Do not combine service databases or copy upstream source code into this repository. Keep upstream projects pinned as Git submodules.

## School data boundary

GTFS contains agency, routes, stops, trips, times, calendars and shapes. Do not put student names, guardian contacts or student-specific pickup assignments in GTFS. Keep those in an authenticated school platform service with least-privilege access and retention controls.
