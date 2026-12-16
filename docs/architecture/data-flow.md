# Transit Stack — Data Flow

## Overview

Transit Stack integrates multiple OneBusAway
services into a unified transit infrastructure.

## 1. Vehicle Location Ingestion

Android Driver Application
|
v
Vehicle Positions API
|
v
PostgreSQL
|
v
GTFS-Realtime Feeds

## 2. Transit Processing

GTFS Static Feed
|
v
Maglev GTFS Importer
|
v
SQLite Transit Database

Vehicle Positions
|
v
GTFS-Realtime
|
v
Maglev Realtime Poller

## 3. Transit APIs

Maglev provides:

- Agency information
- Routes
- Stops
- Trips
- Schedules
- Vehicle information
- Arrival and departure information

## 4. Monitoring

Watchdog
Prometheus
Grafana

## 5. Mobile Applications

Driver Application:

- Authentication
- Vehicle assignment
- Scheduled trip selection
- GPS reporting

Future Parent Application:

- Live bus location
- Arrival predictions
- Pickup and drop notifications
