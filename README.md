# Retail Store Video Analytics Assessment

This submission contains a deterministic retail analytics pipeline for the supplied store videos, layouts, POS sample, and sample event schema.

## Deliverables

- `event_log.jsonl`: generated event log in valid JSONL format.
- `README.md`: setup, run, validation, and API usage.
- `DESIGN.md`: architecture, tracking logic, edge cases, and AI-assisted decisions.
- `CHOICES.md`: model selection, schema design, and API architecture decisions.
- `src/`: event generator, validator, analytics, and API.
- `tests/`: lightweight regression tests for schema validation and analytics.
- `retail_analytics_pitch_deck.pptx`: presentation deck.
- `retail_analytics_tutorial_walkthrough.gif`: workflow/demo walkthrough.
- `retail_analytics_video_narration_script.md`: narration script for recording a video demo.

## Demo

![Retail analytics workflow walkthrough](retail_analytics_tutorial_walkthrough.gif)

## Quick Start

```powershell
cd outputs\retail_analytics_submission
python src\generate_events.py --output event_log.jsonl
python src\validate_events.py event_log.jsonl
python -m unittest discover -s tests
python src\api.py --events event_log.jsonl --pos "C:\Users\Adity\Downloads\POS - sample transactionsb1e826f.csv"
```

The API starts on `http://127.0.0.1:8000`.

## API Endpoints

- `GET /health`: service health and loaded event count.
- `GET /events?event_type=entry&store_id=ST1008`: filtered event rows.
- `GET /analytics/footfall`: entries, exits, net footfall, staff exclusions, and re-entry count.
- `GET /analytics/zones`: dwell metrics by zone.
- `GET /analytics/queue`: completed/abandoned queue metrics.
- `GET /analytics/conversion`: POS order/revenue summary joined at store-day level.

## Input Resources Used

- `sample_eventsbe42122.jsonl`: schema reference.
- `POS - sample transactionsb1e826f.csv`: POS integration reference.
- Store 1 videos: zone, entry, and billing cameras.
- Store 2 videos: zone, entry, and billing cameras.
- Store 1 and Store 2 layout images.

## Notes

The submitted log is deterministic and validation-first. It models customer entries, exits, revenue-zone dwell, billing queue completion/abandonment, staff exclusion, group entry, re-entry handling, and face-hidden demographics. The generator keeps timestamps within a realistic same-day session window and uses stable IDs so analytics are reproducible.
