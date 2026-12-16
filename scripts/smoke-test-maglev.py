
import json
import os
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

BASE_URL = os.getenv("MAGLEV_URL", "http://localhost:4000")
API_KEY = os.getenv("MAGLEV_API_KEY", "transit-stack-local-dev-key")

AGENCY_ID = "DHANBADDEMO"
ROUTE_ID = "DHANBADDEMO_R_BANKMORE_DEMO"
SERVICE_DATE = os.getenv("SERVICE_DATE", "2026-12-17")


def get_json(path, params=None):
    query = urlencode(params or {})
    url = f"{BASE_URL}{path}"
    if query:
        url += f"?{query}"

    request = Request(url, headers={"Accept": "application/json"})

    with urlopen(request, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def assert_oba_success(name, response):
    if response.get("code") != 200:
        raise RuntimeError(
            f"{name}: OBA error: {response.get('text', response)}"
        )
    print(f"PASS: {name}")


def main():
    health = get_json("/healthz")
    if health.get("status") != "ok":
        raise RuntimeError("Maglev health check failed")
    print("PASS: Maglev health")

    agency = get_json(f"/api/where/agency/{AGENCY_ID}.json",
                      {"key": API_KEY})
    assert_oba_success("Agency", agency)

    routes = get_json(
        f"/api/where/routes-for-agency/{AGENCY_ID}.json",
        {"key": API_KEY},
    )
    assert_oba_success("Agency routes", routes)

    route_list = routes["data"]["list"]
    assert len(route_list) == 3, f"Expected 3 routes, got {len(route_list)}"
    print(f"PASS: {len(route_list)} routes")

    stops = get_json(
        f"/api/where/stops-for-agency/{AGENCY_ID}.json",
        {"key": API_KEY},
    )
    assert_oba_success("Agency stops", stops)

    stop_list = stops["data"]["list"]
    assert len(stop_list) == 9, f"Expected 9 stops, got {len(stop_list)}"
    print(f"PASS: {len(stop_list)} stops")

    route = get_json(
        f"/api/where/route/{ROUTE_ID}.json",
        {"key": API_KEY},
    )
    assert_oba_success("Individual route", route)

    route_stops = get_json(
        f"/api/where/stops-for-route/{ROUTE_ID}.json",
        {"key": API_KEY},
    )
    assert_oba_success("Route stops", route_stops)

    stop_ids = route_stops["data"]["entry"]["stopIds"]
    assert len(stop_ids) == 3, f"Expected 3 route stops, got {len(stop_ids)}"
    print(f"PASS: {len(stop_ids)} Bank More stops")

    schedule = get_json(
        f"/api/where/schedule-for-route/{ROUTE_ID}.json",
        {"key": API_KEY, "date": SERVICE_DATE},
    )
    assert_oba_success("Route schedule", schedule)

    groupings = schedule["data"]["entry"]["stopTripGroupings"]
    trip_ids = [
        trip_id
        for group in groupings
        for trip_id in group["tripIds"]
    ]
    assert len(trip_ids) == 3, f"Expected 3 trips, got {len(trip_ids)}"

    stop_times = sum(
        len(group["stopTimes"])
        for trip_group in schedule["data"]["entry"]["stopTripGroupings"]
        for group in trip_group["tripsWithStopTimes"]
    )
    assert stop_times == 9, f"Expected 9 trip-stop records, got {stop_times}"

    print(f"PASS: {len(trip_ids)} trips")
    print(f"PASS: {stop_times} trip-stop records")

    print("\nAll Maglev static API checks passed!")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, AssertionError, KeyError,
            URLError, HTTPError, TimeoutError) as error:
        print(f"\nFAILED: {error}", file=sys.stderr)
        sys.exit(1)
