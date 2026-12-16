#!/usr/bin/env python3
"""Create a Bengaluru-localized copy of the Dhanbad demo GTFS feed.

Place this script at tools/gtfs-generator/build_bengaluru_gps_test_gtfs.py
and run it from any working directory:
    python tools/gtfs-generator/build_bengaluru_gps_test_gtfs.py

It reads the existing Dhanbad ZIP and writes a separate Bengaluru test ZIP.
The source Dhanbad ZIP is never modified.
"""
from __future__ import annotations

import csv
import io
import math
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ZIP = ROOT / "data" / "demo-school" / "dhanbad-school-demo-gtfs.zip"
OUTPUT_ZIP = ROOT / "data" / "demo-school" / "bengaluru-gps-test-gtfs.zip"

# Latest valid GPS fix reported by the phone during the test.
TARGET_LAT = 12.906917
TARGET_LON = 77.558800
ANCHOR_STOP_ID = "STOP_GOVINDPUR_1"
NEW_AGENCY_ID = "BENGALURUDEMO"

REQUIRED_FILES = {
    "agency.txt", "routes.txt", "stops.txt", "trips.txt",
    "stop_times.txt", "calendar.txt", "shapes.txt", "feed_info.txt",
}


def read_table(zf: zipfile.ZipFile, filename: str) -> tuple[list[str], list[dict[str, str]]]:
    try:
        raw = zf.read(filename).decode("utf-8-sig")
    except KeyError as exc:
        raise SystemExit(f"Input feed is missing {filename}") from exc
    reader = csv.DictReader(io.StringIO(raw, newline=""))
    if not reader.fieldnames:
        raise SystemExit(f"{filename} has no CSV header")
    return list(reader.fieldnames), list(reader)


def render_table(headers: list[str], rows: list[dict[str, str]]) -> bytes:
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=headers, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def transform_coordinate(lat_text: str, lon_text: str, anchor_lat: float, anchor_lon: float) -> tuple[str, str]:
    lat = float(lat_text)
    lon = float(lon_text)
    # Translate north/south and compensate longitude for the latitude change,
    # preserving local east-west distances approximately over this small feed.
    new_lat = TARGET_LAT + (lat - anchor_lat)
    scale = math.cos(math.radians(anchor_lat)) / math.cos(math.radians(TARGET_LAT))
    new_lon = TARGET_LON + (lon - anchor_lon) * scale
    return f"{new_lat:.6f}", f"{new_lon:.6f}"


def main() -> None:
    if not SOURCE_ZIP.is_file():
        raise SystemExit(f"Cannot find source feed: {SOURCE_ZIP}")
    if OUTPUT_ZIP.exists():
        raise SystemExit(f"Refusing to overwrite existing output: {OUTPUT_ZIP}\nMove or rename it first if you want to regenerate it.")

    with zipfile.ZipFile(SOURCE_ZIP, "r") as source:
        names = set(source.namelist())
        missing = REQUIRED_FILES - names
        if missing:
            raise SystemExit(f"Source ZIP is missing required GTFS files: {', '.join(sorted(missing))}")

        tables = {name: read_table(source, name) for name in sorted(REQUIRED_FILES)}

    stop_headers, stops = tables["stops.txt"]
    anchor = next((row for row in stops if row.get("stop_id") == ANCHOR_STOP_ID), None)
    if anchor is None:
        raise SystemExit(f"Could not find anchor stop {ANCHOR_STOP_ID} in stops.txt")
    anchor_lat = float(anchor["stop_lat"])
    anchor_lon = float(anchor["stop_lon"])

    # Move every stop and shape point together so route geometry stays local
    # to the phone's real GPS position. This is synthetic test geography only.
    for index, row in enumerate(stops, start=1):
        row["stop_lat"], row["stop_lon"] = transform_coordinate(
            row["stop_lat"], row["stop_lon"], anchor_lat, anchor_lon
        )
        if "stop_name" in row:
            row["stop_name"] = f"Bengaluru GPS Test Stop {index}"

    shape_headers, shapes = tables["shapes.txt"]
    for row in shapes:
        row["shape_pt_lat"], row["shape_pt_lon"] = transform_coordinate(
            row["shape_pt_lat"], row["shape_pt_lon"], anchor_lat, anchor_lon
        )

    agency_headers, agencies = tables["agency.txt"]
    for row in agencies:
        row["agency_id"] = NEW_AGENCY_ID
        row["agency_name"] = "Bengaluru GPS Test Agency (Fictional)"
        row["agency_url"] = "https://example.com/bengaluru-gps-test"
        row["agency_timezone"] = "Asia/Kolkata"

    route_headers, routes = tables["routes.txt"]
    for row in routes:
        row["agency_id"] = NEW_AGENCY_ID
        row["route_long_name"] = f"Bengaluru GPS Test Route {row.get('route_short_name', '')}".strip()

    trip_headers, trips = tables["trips.txt"]
    for row in trips:
        row["trip_headsign"] = "Bengaluru GPS Test Terminal"

    feed_headers, feed_info = tables["feed_info.txt"]
    for row in feed_info:
        row["feed_publisher_name"] = "Transit Stack Bengaluru GPS Test"
        row["feed_publisher_url"] = "https://example.com/transit-stack-bengaluru-test"
        row["feed_version"] = "bengaluru-gps-test-1.0"

    # Keep the same eight GTFS tables and timetable; only the agency metadata,
    # labels, and geographic coordinates change.
    with zipfile.ZipFile(OUTPUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as output:
        for filename in sorted(tables):
            headers, rows = tables[filename]
            output.writestr(filename, render_table(headers, rows))

    with zipfile.ZipFile(OUTPUT_ZIP, "r") as check:
        assert set(check.namelist()) == REQUIRED_FILES
        check_tables = {name: read_table(check, name)[1] for name in REQUIRED_FILES}
        assert len(check_tables["agency.txt"]) == 1
        assert len(check_tables["routes.txt"]) == 3
        assert len(check_tables["stops.txt"]) == 9
        assert len(check_tables["trips.txt"]) == 9
        assert len(check_tables["stop_times.txt"]) == 27
        assert check_tables["agency.txt"][0]["agency_id"] == NEW_AGENCY_ID
        assert check_tables["routes.txt"][0]["agency_id"] == NEW_AGENCY_ID

    first_stop = next(row for row in stops if row["stop_id"] == ANCHOR_STOP_ID)
    print(f"Created: {OUTPUT_ZIP}")
    print("Summary: 1 agency, 3 routes, 9 stops, 9 trips, 27 stop times.")
    print(f"New agency ID: {NEW_AGENCY_ID}")
    print(f"Anchor stop {ANCHOR_STOP_ID}: {first_stop['stop_lat']}, {first_stop['stop_lon']}")
    print("The original Dhanbad ZIP was not changed. All Bengaluru coordinates are synthetic test geometry.")


if __name__ == "__main__":
    main()
