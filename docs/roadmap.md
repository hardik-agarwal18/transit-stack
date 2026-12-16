# Roadmap

## M0 — Repository and reproducible local setup
- [ ] Add and pin upstream submodules
- [ ] Start PostgreSQL using root Compose
- [ ] Run Vehicle Positions from source with the Dhanbad demo GTFS

## M1 — Android-to-GTFS-RT vertical slice
- [ ] Create admin, driver, vehicle and assignment
- [ ] Build/install Android debug APK
- [ ] Start trip and send live GPS
- [ ] Verify active vehicle in GTFS-RT JSON/protobuf

## M2 — Maglev integration
- [ ] Configure Maglev static GTFS input
- [ ] Configure VP and TU feed URLs
- [ ] Verify health endpoint and transit API responses
- [ ] Check data freshness and agency/route/trip identifiers

## M3 — Observability and diagnostics
- [ ] Add Watchdog config for this Maglev deployment
- [ ] Start Watchdog's own Compose stack
- [ ] Resolve port collisions
- [ ] Configure Prometheus/Grafana dashboards and alert receiver
- [ ] Use Maglev Validator for manual debugging

## M4 — School-specific product
- [ ] Replace synthetic route data with permissioned real routes
- [ ] Define school, guardian, student and route domain model
- [ ] Define boarding/drop-off workflows and access control
- [ ] Build operator and parent applications

## Explicit non-goals for M0/M1
- No Kubernetes
- No Kafka/Redis unless measured requirements justify them
- No custom driver app rewrite
- No student personal information inside GTFS/GTFS-RT
- No production deployment using local HTTP or demo credentials
