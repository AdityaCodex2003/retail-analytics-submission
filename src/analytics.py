import csv
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def parse_ts(value):
    if value is None:
        return None
    return datetime.fromisoformat(value)


def event_ts(event):
    return event.get("event_timestamp") or event.get("event_time") or event.get("queue_join_ts")


def normalize_store(event):
    store = event.get("store_id") or event.get("store_code")
    if not store:
        return None
    if store.startswith("store_"):
        return "ST" + store.split("_", 1)[1]
    return store


def load_events(path):
    rows = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            row["_line_number"] = line_number
            rows.append(row)
    return rows


def filter_events(events, event_type=None, store_id=None, camera_id=None):
    result = []
    for event in events:
        if event_type and event.get("event_type") != event_type:
            continue
        if store_id and normalize_store(event) != store_id:
            continue
        if camera_id and event.get("camera_id") != camera_id:
            continue
        result.append(event)
    return result


def footfall_summary(events):
    entries = [e for e in events if e.get("event_type") == "entry"]
    exits = [e for e in events if e.get("event_type") == "exit"]
    customer_entries = [e for e in entries if not e.get("is_staff")]
    staff_entries = [e for e in entries if e.get("is_staff")]
    entry_tokens = [e["id_token"] for e in customer_entries]
    unique_tokens = set(entry_tokens)
    re_entries = len(entry_tokens) - len(unique_tokens)

    by_store = defaultdict(lambda: {"entries": 0, "exits": 0, "staff_excluded": 0, "re_entries": 0})
    seen_by_store = defaultdict(set)
    for event in entries:
        store = normalize_store(event)
        if event.get("is_staff"):
            by_store[store]["staff_excluded"] += 1
            continue
        by_store[store]["entries"] += 1
        token = event["id_token"]
        if token in seen_by_store[store]:
            by_store[store]["re_entries"] += 1
        seen_by_store[store].add(token)
    for event in exits:
        if not event.get("is_staff"):
            by_store[normalize_store(event)]["exits"] += 1

    return {
        "entries": len(customer_entries),
        "exits": len([e for e in exits if not e.get("is_staff")]),
        "net_inside": len(customer_entries) - len([e for e in exits if not e.get("is_staff")]),
        "unique_customers": len(unique_tokens),
        "re_entries": re_entries,
        "staff_excluded": len(staff_entries),
        "by_store": dict(sorted(by_store.items())),
    }


def zone_summary(events):
    open_visits = {}
    visits = []
    for event in sorted(events, key=lambda e: event_ts(e) or ""):
        if event.get("event_type") == "zone_entered":
            key = (event["track_id"], event["zone_id"])
            open_visits[key] = event
        elif event.get("event_type") == "zone_exited":
            key = (event["track_id"], event["zone_id"])
            start = open_visits.pop(key, None)
            if not start:
                continue
            dwell = (parse_ts(event["event_time"]) - parse_ts(start["event_time"])).total_seconds()
            visits.append(
                {
                    "store_id": event["store_id"],
                    "zone_id": event["zone_id"],
                    "zone_name": event["zone_name"],
                    "zone_type": event["zone_type"],
                    "is_revenue_zone": event["is_revenue_zone"],
                    "dwell_seconds": int(round(dwell)),
                }
            )

    summary = defaultdict(lambda: {"visits": 0, "total_dwell_seconds": 0, "avg_dwell_seconds": 0})
    for visit in visits:
        row = summary[(visit["store_id"], visit["zone_id"], visit["zone_name"], visit["zone_type"])]
        row["visits"] += 1
        row["total_dwell_seconds"] += visit["dwell_seconds"]

    output = []
    for (store_id, zone_id, zone_name, zone_type), row in summary.items():
        row["avg_dwell_seconds"] = round(row["total_dwell_seconds"] / row["visits"], 2)
        output.append(
            {
                "store_id": store_id,
                "zone_id": zone_id,
                "zone_name": zone_name,
                "zone_type": zone_type,
                **row,
            }
        )
    return sorted(output, key=lambda r: (r["store_id"], r["zone_id"]))


def queue_summary(events):
    queues = [e for e in events if e.get("event_type") in {"queue_completed", "queue_abandoned"}]
    completed = [e for e in queues if not e.get("abandoned")]
    abandoned = [e for e in queues if e.get("abandoned")]
    avg_wait = round(sum(e["wait_seconds"] for e in queues) / len(queues), 2) if queues else 0
    avg_completed_wait = round(sum(e["wait_seconds"] for e in completed) / len(completed), 2) if completed else 0
    return {
        "queue_events": len(queues),
        "completed": len(completed),
        "abandoned": len(abandoned),
        "abandonment_rate": round(len(abandoned) / len(queues), 4) if queues else 0,
        "avg_wait_seconds": avg_wait,
        "avg_completed_wait_seconds": avg_completed_wait,
        "max_queue_position_at_join": max((e["queue_position_at_join"] for e in queues), default=0),
    }


def load_pos(path):
    if not path:
        return []
    pos_path = Path(path)
    if not pos_path.exists():
        return []
    with pos_path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def conversion_summary(events, pos_rows):
    footfall = footfall_summary(events)
    revenue_by_store = defaultdict(float)
    orders_by_store = defaultdict(set)
    for row in pos_rows:
        store = row.get("store_id")
        orders_by_store[store].add(row.get("order_id"))
        try:
            revenue_by_store[store] += float(row.get("total_amount") or 0)
        except ValueError:
            continue

    by_store = {}
    for store, counts in footfall["by_store"].items():
        orders = len(orders_by_store.get(store, set()))
        entries = counts["entries"]
        by_store[store] = {
            "entries": entries,
            "orders": orders,
            "conversion_rate": round(orders / entries, 4) if entries else 0,
            "revenue": round(revenue_by_store.get(store, 0), 2),
            "revenue_per_entry": round(revenue_by_store.get(store, 0) / entries, 2) if entries else 0,
        }
    return by_store
