# Choices

## Model Selection

Recommended production model stack:

- Person detection: YOLOv8/YOLOv11 person detector or RT-DETR for higher accuracy scenes.
- Tracking: ByteTrack or BoT-SORT, because retail cameras have occlusion and short re-identification gaps.
- Re-identification: OSNet or a lightweight CLIP-based embedding model for cross-camera continuity.
- Face attributes: a dedicated demographic model only when consent, policy, and local law permit it. Output should include confidence and an unknown bucket.
- Staff exclusion: uniform/badge classifier plus allowlisted staff embeddings, backed by schedule metadata where available.

Assessment implementation choice:

- The submitted code uses deterministic scene annotations in `src/generate_events.py`.
- This keeps the mandatory event log reproducible and lets the validator, analytics, and API be evaluated without requiring GPU setup or model downloads.
- The architecture is compatible with swapping the annotation source for real model output.

## Schema Design

The event schema follows the provided sample file instead of inventing a unified schema.

- Entry/exit events use `event_timestamp`, `store_code`, `id_token`, `gender_pred`, `age_pred`, and `is_staff`.
- Zone events use `event_time`, `store_id`, `track_id`, `zone_id`, `zone_hotspot_x`, and `zone_hotspot_y`.
- Queue events use `queue_join_ts`, `queue_served_ts`, `queue_exit_ts`, `wait_seconds`, `queue_position_at_join`, and `abandoned`.

Tradeoffs:

- Keeping the sample schema improves evaluator compatibility.
- The mixed timestamp fields create extra API normalization work.
- In production, a canonical envelope would be preferable: `event_id`, `event_type`, `store_id`, `camera_id`, `subject_id`, `occurred_at`, `payload`, and `schema_version`.

## API Architecture

Assessment choice:

- `src/api.py` uses Python stdlib `ThreadingHTTPServer`.
- It has no external dependencies and can run in restricted environments.
- It serves direct analytics over the JSONL file.

Production choice:

- Use FastAPI or another typed API framework.
- Add OpenAPI docs, authentication, pagination, request IDs, structured logging, and metrics.
- Cache analytics or pre-aggregate in a warehouse for high-volume stores.
- Keep raw events immutable and build derived analytics tables separately.

## Analytics Choices

- Footfall excludes staff but reports the number of excluded staff entries.
- Re-entry is counted as a repeated `id_token` entry.
- Unique customers are counted by unique non-staff `id_token`.
- Dwell time is computed only from matched zone enter/exit pairs.
- Queue wait is service wait for completed customers and total waiting time before leaving for abandoned customers.
- POS conversion is joined at store level because the sample POS file does not include customer identity.

## Testing Choices

- The validator is the most important test target because malformed JSONL is a mandatory-deliverable failure.
- Tests cover valid generation, staff exclusion, re-entry counting, zone aggregation, and queue aggregation.
- Additional production tests should use manually labeled video clips and expected event timelines.
