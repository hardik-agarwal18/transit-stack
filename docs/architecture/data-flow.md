# Data flow

1. Driver signs in to Vehicle Positions using a driver account created by the operator.
2. Driver selects an assigned vehicle, a GTFS route and a scheduled trip/run.
3. Android location service reports GPS fixes to `POST /api/v1/locations` while the trip is active.
4. Vehicle Positions updates its active vehicle state and persists location history in PostgreSQL.
5. Vehicle Positions serves GTFS-Realtime Vehicle Positions at `/gtfs-rt/vehicle-positions` and Trip Updates at `/gtfs-rt/trip-updates` (where enabled/available in the deployed version).
6. Maglev imports the same static GTFS ZIP and polls Vehicle Positions' realtime feeds.
7. Apps use Maglev's REST API for transit-oriented presentation. The operator may also use Vehicle Positions' built-in admin UI.
8. Watchdog observes the deployed OBA API and feed health; Maglev Validator is used for manual troubleshooting.

The initial acceptance test stops after step 5. Do not add downstream services until the feed is correct.
