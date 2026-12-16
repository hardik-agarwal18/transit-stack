#!/usr/bin/env python3
"""Build a clearly fictional Dhanbad school GTFS demo feed.

The routes/stops/coordinates are synthetic test data, not real school routes.
Run: python build_gtfs.py
Output: dhanbad-school-demo-gtfs.zip
"""
from __future__ import annotations

import csv
import math
import zipfile
from datetime import date
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
ZIP_PATH = OUT_DIR / "dhanbad-school-demo-gtfs.zip"

# These sample coordinates are approximate, synthetic points around Dhanbad.
# They are deliberately labelled DEMO and must not be treated as actual stops.
SCHOOL = (23.80000, 86.45500)

routes = [
    {
        "route_id": "R_GOVINDPUR_DEMO",
        "route_short_name": "G1",
        "route_long_name": "Govindpur Demo Route to School",
        "shape_id": "SH_GOVINDPUR_DEMO",
        "stops": [
            ("STOP_GOVINDPUR_1", "Govindpur Demo Pickup", 23.80800, 86.47400),
            ("STOP_AMAGHATA_1", "Amaghata Demo Stop", 23.80400, 86.46500),
            ("STOP_SCHOOL_1", "Demo School Campus", *SCHOOL),
        ],
    },
    {
        "route_id": "R_SARAIDHELA_DEMO",
        "route_short_name": "S1",
        "route_long_name": "Saraidhela Demo Route to School",
        "shape_id": "SH_SARAIDHELA_DEMO",
        "stops": [
            ("STOP_SARAIDHELA_1", "Saraidhela Demo Pickup", 23.77700, 86.43000),
            ("STOP_KUSUMVIHAR_1", "Kusum Vihar Demo Stop", 23.78700, 86.43800),
            ("STOP_SCHOOL_2", "Demo School Campus - Saraidhela Route", *SCHOOL),
        ],
    },
    {
        "route_id": "R_BANKMORE_DEMO",
        "route_short_name": "B1",
        "route_long_name": "Bank More Demo Route to School",
        "shape_id": "SH_BANKMORE_DEMO",
        "stops": [
            ("STOP_BANKMORE_1", "Bank More Demo Pickup", 23.79500, 86.42900),
            ("STOP_COURTMORE_1", "Court More Demo Stop", 23.79800, 86.44200),
            ("STOP_SCHOOL_3", "Demo School Campus - Bank More Route", *SCHOOL),
        ],
    },
]

# Synthetic weekday timetable. Each route has three selectable runs.
# The times are examples only; replace with the school's actual timetable.
run_starts = ["07:00:00", "13:00:00", "16:00:00"]
run_labels = ["Morning", "Midday", "Afternoon"]


def haversine_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    dlat, dlon = lat2 - lat1, lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 6371000.0 * 2 * math.asin(math.sqrt(h))


def add_minutes(hms: str, minutes: int) -> str:
    h, m, s = map(int, hms.split(":"))
    total = h * 60 + m + minutes
    return f"{total // 60:02d}:{total % 60:02d}:{s:02d}"


def write_csv(path: Path, headers: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    feed_dir = OUT_DIR / "feed"
    feed_dir.mkdir(exist_ok=True)

    write_csv(feed_dir / "agency.txt",
              ["agency_id", "agency_name", "agency_url", "agency_timezone", "agency_lang"],
              [{"agency_id": "DHANBAD_DEMO", "agency_name": "Dhanbad School Demo (Fictional)",
                "agency_url": "https://example.com/dhanbad-school-demo", "agency_timezone": "Asia/Kolkata",
                "agency_lang": "en"}])

    route_rows = []
    stop_rows = []
    trip_rows = []
    stop_time_rows = []
    shape_rows = []

    for route in routes:
        route_rows.append({
            "route_id": route["route_id"],
            "agency_id": "DHANBAD_DEMO",
            "route_short_name": route["route_short_name"],
            "route_long_name": route["route_long_name"],
            "route_type": 3,
            "route_color": "245A8D",
            "route_text_color": "FFFFFF",
        })

        stop_coords: list[tuple[float, float]] = []
        distances = [0.0]
        for idx, (stop_id, stop_name, lat, lon) in enumerate(route["stops"]):
            stop_rows.append({
                "stop_id": stop_id,
                "stop_name": stop_name,
                "stop_lat": f"{lat:.6f}",
                "stop_lon": f"{lon:.6f}",
                "location_type": 0,
            })
            coord = (lat, lon)
            stop_coords.append(coord)
            if idx:
                distances.append(distances[-1] + haversine_m(stop_coords[idx - 1], coord))

        for seq, (coord, dist) in enumerate(zip(stop_coords, distances), start=1):
            shape_rows.append({
                "shape_id": route["shape_id"],
                "shape_pt_lat": f"{coord[0]:.6f}",
                "shape_pt_lon": f"{coord[1]:.6f}",
                "shape_pt_sequence": seq * 10,
                "shape_dist_traveled": f"{dist:.1f}",
            })

        for run_idx, (start_time, label) in enumerate(zip(run_starts, run_labels), start=1):
            trip_id = f"T_{route['route_short_name']}_{label.upper()}"
            trip_rows.append({
                "route_id": route["route_id"],
                "service_id": "WEEKDAYS",
                "trip_id": trip_id,
                "trip_headsign": "Demo School Campus",
                "direction_id": 0,
                "shape_id": route["shape_id"],
            })
            for stop_idx, (stop_id, _name, _lat, _lon) in enumerate(route["stops"]):
                arrival = add_minutes(start_time, stop_idx * 10)
                departure = arrival
                stop_time_rows.append({
                    "trip_id": trip_id,
                    "arrival_time": arrival,
                    "departure_time": departure,
                    "stop_id": stop_id,
                    "stop_sequence": (stop_idx + 1) * 10,
                    "shape_dist_traveled": f"{distances[stop_idx]:.1f}",
                    "timepoint": 1,
                })

    write_csv(feed_dir / "routes.txt",
              ["route_id", "agency_id", "route_short_name", "route_long_name", "route_type", "route_color", "route_text_color"],
              route_rows)
    write_csv(feed_dir / "stops.txt",
              ["stop_id", "stop_name", "stop_lat", "stop_lon", "location_type"],
              stop_rows)
    write_csv(feed_dir / "trips.txt",
              ["route_id", "service_id", "trip_id", "trip_headsign", "direction_id", "shape_id"],
              trip_rows)
    write_csv(feed_dir / "stop_times.txt",
              ["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence", "shape_dist_traveled", "timepoint"],
              stop_time_rows)

    # Service begins on 16 Dec 2026 (the current project date) and runs weekdays.
    write_csv(feed_dir / "calendar.txt",
              ["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "start_date", "end_date"],
              [{"service_id": "WEEKDAYS", "monday": 1, "tuesday": 1, "wednesday": 1,
                "thursday": 1, "friday": 1, "saturday": 0, "sunday": 0,
                "start_date": "20261216", "end_date": "20271231"}])

    write_csv(feed_dir / "shapes.txt",
              ["shape_id", "shape_pt_lat", "shape_pt_lon", "shape_pt_sequence", "shape_dist_traveled"],
              shape_rows)

    write_csv(feed_dir / "feed_info.txt",
              ["feed_publisher_name", "feed_publisher_url", "feed_lang", "feed_start_date", "feed_end_date", "feed_version"],
              [{"feed_publisher_name": "Transit Stack Demo", "feed_publisher_url": "https://example.com/transit-stack-demo",
                "feed_lang": "en", "feed_start_date": "20261216", "feed_end_date": "20271231",
                "feed_version": "dhanbad-school-demo-1.0"}])

    # Minimal structural checks before packaging.
    assert len(routes) == 3
    assert len(stop_rows) == 9
    assert len(trip_rows) == 9
    assert len(stop_time_rows) == 27
    assert all(row["shape_id"] for row in trip_rows)
    assert all(row["shape_dist_traveled"] is not None for row in shape_rows)

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file in sorted(feed_dir.glob("*.txt")):
            zf.write(file, arcname=file.name)

    print(f"Created: {ZIP_PATH}")
    print(f"Files: {', '.join(sorted(p.name for p in feed_dir.glob('*.txt')))}")
    print("Summary: 1 fictional agency, 3 routes, 9 stops, 9 trips, 27 stop times.")
    print("Reminder: coordinates, routes and timetable are synthetic demo data.")


if __name__ == "__main__":
    main()
