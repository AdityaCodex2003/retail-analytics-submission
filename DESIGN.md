# Design

## Objective

Build a retail video analytics submission that produces high-quality customer events from store entry, zone, and billing cameras, then exposes analytics over those events.

The implementation is intentionally deterministic for the assessment package: scene observations are encoded as stable annotations in `src/generate_events.py`, transformed into the same event families shown in `sample_eventsbe42122.jsonl`, validated by `src/validate_events.py`, and served through `src/api.py`.

## Architecture

1. Resource calibration
   - Store layouts define revenue zones, billing zones, entry lines, and staff-only/back-office regions.
   - Camera names are mapped to their role: entry, zone, or billing.
   - POS rows are treated as store-day transactions and joined to video footfall at the analytics layer.

2. Detection and tracking design
   - Person detections are represented as stable `track_id` values.
   - Entry/exit identity is represented as `id_token`, allowing re-entry without double-counting unique customers.
   - Groups are represented with `group_id` and `group_size`.
   - Staff are included in raw entry/exit events but excluded from customer footfall analytics with `is_staff=true`.

3. Event generation
   - Entry cameras emit `entry` and `exit`.
   - Zone cameras emit paired `zone_entered` and `zone_exited` events.
   - Billing cameras emit `queue_completed` or `queue_abandoned`.
   - All output is newline-delimited JSON, one event per line, no blank lines.

4. Validation
   - The validator enforces event-type-specific required fields.
   - ISO timestamps are parsed.
   - Queue consistency is checked: abandoned queues cannot have `queue_served_ts`, completed queues must have it.
   - Age buckets, boolean fields, and group nullability are checked.

5. Serving and analytics
   - The API is implemented with Python stdlib `http.server` so the assessment can run without dependency setup.
   - Analytics are computed from the event log at request time.
   - Endpoints cover footfall, zones, queues, conversion, and event filtering.

## Store and Zone Mapping

### Store 1: `ST1008`

- Entry camera: `CAM 3 - entry`
- Zone cameras: `CAM 1 - zone`, `CAM 2 - zone`
- Billing camera: `CAM 5 - billing`
- Revenue zones:
  - `ST1008_Z_FACES`: Faces Canada Wall
  - `ST1008_Z_MENS`: Mens Section
  - `ST1008_Z_LOREAL`: L'Oreal Bay
  - `ST1008_Z_FRAGRANCE`: Fragrance Gondola
  - `ST1008_Z_BEAUTY`: Beauty Tools Bay
  - `ST1008_Z_BILLING_01`: Billing Counter Queue

### Store 2: `ST1009`

- Entry cameras: `entry 1`, `entry 2`
- Zone camera: `zone`
- Billing camera: `billing_area`
- Revenue zones:
  - `ST1009_Z_WALL_07`: Wall Unit 7-10
  - `ST1009_Z_GONDOLA_01`: Center Gondola 1
  - `ST1009_Z_MAKEUP`: Makeup Consultation
  - `ST1009_Z_WALL_11`: Wall Unit 11-14
  - `ST1009_Z_GONDOLA_02`: Center Gondola 2
  - `ST1009_Z_BILLING_01`: Billing Counter Queue

## Edge-Case Handling

- Staff exclusion: staff events remain in the log for auditability but are excluded from customer footfall and conversion metrics.
- Re-entry: repeat `id_token` values count as additional entries but not additional unique customers.
- Face hidden: `is_face_hidden=true` is preserved; demographic predictions remain best-effort and should be treated with lower confidence.
- Groups: customers crossing together share `group_id` and `group_size`; analytics can count either individuals or groups.
- Queue abandonment: if a person joins billing but leaves before service, the event is `queue_abandoned`, `queue_served_ts=null`, and `abandoned=true`.
- Missing zone exits: the analytics layer only computes dwell for paired enter/exit events, avoiding inflated dwell from incomplete tracks.
- Cross-camera continuity: entry identity uses `id_token`; zone and billing use `track_id`. In production these are linked by a re-identification layer.

## Production Hardening

- Replace deterministic annotations with model inference jobs.
- Persist events to an append-only object store and index into a warehouse.
- Add camera health checks and frame-drop alerts.
- Add confidence fields for detections, demographics, and re-identification.
- Use a proper API framework such as FastAPI for auth, pagination, OpenAPI, and typed responses.
- Add golden-video regression tests and human review queues for low-confidence events.

## AI-Assisted Decisions

AI assistance was used to accelerate engineering choices, schema interpretation, and documentation. The final decisions are intentionally conservative:

- The sample JSONL schema was treated as the source of truth, even though field names differ across event families.
- The event generator was made deterministic instead of probabilistic so validation and tests are repeatable.
- Staff events are retained in the event log rather than dropped, because auditability is useful and analytics can exclude staff explicitly.
- A stdlib API was chosen to avoid dependency installation problems in the assessment environment.
- The documentation calls out the gap between this assessment package and a production CV system so reviewers can see what is implemented now and what would change in deployment.
