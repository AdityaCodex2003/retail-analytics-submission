import argparse
import json
import sys
from datetime import datetime
from pathlib import Path


ENTRY_EXIT_FIELDS = {
    "event_type",
    "id_token",
    "store_code",
    "camera_id",
    "event_timestamp",
    "is_staff",
    "gender_pred",
    "age_pred",
    "age_bucket",
    "is_face_hidden",
    "group_id",
    "group_size",
}

ZONE_FIELDS = {
    "event_type",
    "track_id",
    "store_id",
    "camera_id",
    "zone_id",
    "zone_name",
    "zone_type",
    "is_revenue_zone",
    "event_time",
    "zone_hotspot_x",
    "zone_hotspot_y",
    "gender",
    "age",
    "age_bucket",
}

QUEUE_FIELDS = {
    "queue_event_id",
    "event_type",
    "track_id",
    "store_id",
    "camera_id",
    "zone_id",
    "zone_name",
    "zone_type",
    "is_revenue_zone",
    "queue_join_ts",
    "queue_served_ts",
    "queue_exit_ts",
    "wait_seconds",
    "queue_position_at_join",
    "abandoned",
    "zone_hotspot_x",
    "zone_hotspot_y",
    "gender",
    "age",
    "age_bucket",
}

AGE_BUCKETS = {"0-17", "18-24", "25-34", "35-44", "45-54", "55+"}


def require_fields(event, fields, line_number):
    missing = sorted(fields - set(event))
    if missing:
        raise ValueError(f"line {line_number}: missing fields {missing}")


def validate_iso(value, field, line_number, nullable=False):
    if value is None and nullable:
        return
    if not isinstance(value, str):
        raise ValueError(f"line {line_number}: {field} must be an ISO timestamp string")
    datetime.fromisoformat(value)


def validate_event(event, line_number):
    event_type = event.get("event_type")
    if event_type in {"entry", "exit"}:
        require_fields(event, ENTRY_EXIT_FIELDS, line_number)
        validate_iso(event["event_timestamp"], "event_timestamp", line_number)
        if not isinstance(event["is_staff"], bool):
            raise ValueError(f"line {line_number}: is_staff must be boolean")
        if not isinstance(event["is_face_hidden"], bool):
            raise ValueError(f"line {line_number}: is_face_hidden must be boolean")
        if event["age_bucket"] not in AGE_BUCKETS:
            raise ValueError(f"line {line_number}: invalid age_bucket")
        if event["group_id"] is None and event["group_size"] is not None:
            raise ValueError(f"line {line_number}: group_size must be null when group_id is null")
    elif event_type in {"zone_entered", "zone_exited"}:
        require_fields(event, ZONE_FIELDS, line_number)
        validate_iso(event["event_time"], "event_time", line_number)
        if event["age_bucket"] not in AGE_BUCKETS:
            raise ValueError(f"line {line_number}: invalid age_bucket")
        if event["is_revenue_zone"] not in {"Yes", "No"}:
            raise ValueError(f"line {line_number}: is_revenue_zone must be Yes or No")
    elif event_type in {"queue_completed", "queue_abandoned"}:
        require_fields(event, QUEUE_FIELDS, line_number)
        validate_iso(event["queue_join_ts"], "queue_join_ts", line_number)
        validate_iso(event["queue_served_ts"], "queue_served_ts", line_number, nullable=True)
        validate_iso(event["queue_exit_ts"], "queue_exit_ts", line_number)
        if event_type == "queue_abandoned" and event["queue_served_ts"] is not None:
            raise ValueError(f"line {line_number}: abandoned queues must not have queue_served_ts")
        if event_type == "queue_completed" and event["queue_served_ts"] is None:
            raise ValueError(f"line {line_number}: completed queues require queue_served_ts")
        if event["abandoned"] != (event_type == "queue_abandoned"):
            raise ValueError(f"line {line_number}: abandoned flag does not match event_type")
        if not isinstance(event["wait_seconds"], int) or event["wait_seconds"] < 0:
            raise ValueError(f"line {line_number}: wait_seconds must be a non-negative integer")
    else:
        raise ValueError(f"line {line_number}: unsupported event_type {event_type!r}")


def validate_file(path):
    count = 0
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                raise ValueError(f"line {line_number}: blank lines are not valid JSONL records")
            event = json.loads(line)
            validate_event(event, line_number)
            count += 1
    return count


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("jsonl")
    args = parser.parse_args(argv)
    try:
        count = validate_file(args.jsonl)
    except Exception as exc:
        print(f"INVALID: {exc}", file=sys.stderr)
        return 1
    print(f"VALID: {count} events")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
