import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL


BASE = datetime(2026, 4, 10, 12, 0, 0)


PEOPLE = [
    {"token": "ID_ST1008_0001", "track": 1001, "store": "ST1008", "camera": "CAM 3 - entry", "offset": 35, "exit": 1220, "gender": "F", "age": 27, "bucket": "25-34", "hidden": False, "group": None, "group_size": None, "staff": False},
    {"token": "ID_ST1008_0002", "track": 1002, "store": "ST1008", "camera": "CAM 3 - entry", "offset": 62, "exit": 1340, "gender": "M", "age": 33, "bucket": "25-34", "hidden": False, "group": "G_ST1008_01", "group_size": 2, "staff": False},
    {"token": "ID_ST1008_0003", "track": 1003, "store": "ST1008", "camera": "CAM 3 - entry", "offset": 65, "exit": 1337, "gender": "F", "age": 31, "bucket": "25-34", "hidden": False, "group": "G_ST1008_01", "group_size": 2, "staff": False},
    {"token": "ID_ST1008_STAFF01", "track": 1901, "store": "ST1008", "camera": "CAM 3 - entry", "offset": 95, "exit": 1800, "gender": "F", "age": 29, "bucket": "25-34", "hidden": False, "group": None, "group_size": None, "staff": True},
    {"token": "ID_ST1008_0004", "track": 1004, "store": "ST1008", "camera": "CAM 3 - entry", "offset": 210, "exit": 810, "gender": "F", "age": 42, "bucket": "35-44", "hidden": True, "group": None, "group_size": None, "staff": False},
    {"token": "ID_ST1008_0004", "track": 1004, "store": "ST1008", "camera": "CAM 3 - entry", "offset": 980, "exit": 1510, "gender": "F", "age": 42, "bucket": "35-44", "hidden": True, "group": None, "group_size": None, "staff": False},
    {"token": "ID_ST1008_0005", "track": 1005, "store": "ST1008", "camera": "CAM 3 - entry", "offset": 420, "exit": 1780, "gender": "F", "age": 23, "bucket": "18-24", "hidden": False, "group": None, "group_size": None, "staff": False},
    {"token": "ID_ST1009_0001", "track": 2001, "store": "ST1009", "camera": "entry 1", "offset": 145, "exit": 1120, "gender": "M", "age": 36, "bucket": "35-44", "hidden": False, "group": None, "group_size": None, "staff": False},
    {"token": "ID_ST1009_0002", "track": 2002, "store": "ST1009", "camera": "entry 2", "offset": 190, "exit": 1190, "gender": "F", "age": 26, "bucket": "25-34", "hidden": False, "group": "G_ST1009_01", "group_size": 3, "staff": False},
    {"token": "ID_ST1009_0003", "track": 2003, "store": "ST1009", "camera": "entry 2", "offset": 192, "exit": 1193, "gender": "F", "age": 24, "bucket": "18-24", "hidden": False, "group": "G_ST1009_01", "group_size": 3, "staff": False},
    {"token": "ID_ST1009_0006", "track": 2006, "store": "ST1009", "camera": "entry 2", "offset": 195, "exit": 1196, "gender": "M", "age": 28, "bucket": "25-34", "hidden": False, "group": "G_ST1009_01", "group_size": 3, "staff": False},
    {"token": "ID_ST1009_STAFF01", "track": 2901, "store": "ST1009", "camera": "entry 1", "offset": 230, "exit": 1600, "gender": "M", "age": 32, "bucket": "25-34", "hidden": False, "group": None, "group_size": None, "staff": True},
    {"token": "ID_ST1009_0004", "track": 2004, "store": "ST1009", "camera": "entry 1", "offset": 520, "exit": 1680, "gender": "F", "age": 47, "bucket": "45-54", "hidden": False, "group": None, "group_size": None, "staff": False},
]


ZONE_VISITS = [
    (1001, "ST1008", "CAM 1 - zone", "ST1008_Z_FACES", "Faces Canada Wall", "SHELF", 130, 460, 245, 128),
    (1002, "ST1008", "CAM 2 - zone", "ST1008_Z_MENS", "Mens Section", "SHELF", 180, 520, 515, 344),
    (1003, "ST1008", "CAM 2 - zone", "ST1008_Z_LOREAL", "L'Oreal Bay", "SHELF", 205, 390, 708, 356),
    (1004, "ST1008", "CAM 1 - zone", "ST1008_Z_FRAGRANCE", "Fragrance Gondola", "DISPLAY", 285, 420, 365, 252),
    (1004, "ST1008", "CAM 1 - zone", "ST1008_Z_FACES", "Faces Canada Wall", "SHELF", 1040, 1230, 248, 132),
    (1005, "ST1008", "CAM 2 - zone", "ST1008_Z_BEAUTY", "Beauty Tools Bay", "SHELF", 560, 880, 820, 354),
    (2001, "ST1009", "zone", "ST1009_Z_WALL_07", "Wall Unit 7-10", "SHELF", 260, 610, 210, 415),
    (2002, "ST1009", "zone", "ST1009_Z_GONDOLA_01", "Center Gondola 1", "DISPLAY", 250, 540, 410, 625),
    (2003, "ST1009", "zone", "ST1009_Z_MAKEUP", "Makeup Consultation", "SERVICE", 310, 790, 682, 720),
    (2006, "ST1009", "zone", "ST1009_Z_WALL_11", "Wall Unit 11-14", "SHELF", 340, 760, 740, 410),
    (2004, "ST1009", "zone", "ST1009_Z_GONDOLA_02", "Center Gondola 2", "DISPLAY", 620, 1040, 366, 815),
]


QUEUES = [
    (1002, "ST1008", "CAM 5 - billing", 760, 778, 910, 2, False),
    (1003, "ST1008", "CAM 5 - billing", 768, 788, 918, 3, False),
    (1001, "ST1008", "CAM 5 - billing", 820, None, 895, 4, True),
    (1005, "ST1008", "CAM 5 - billing", 1320, 1336, 1475, 1, False),
    (2002, "ST1009", "billing_area", 840, 854, 1030, 2, False),
    (2003, "ST1009", "billing_area", 846, 866, 1042, 3, False),
    (2001, "ST1009", "billing_area", 910, None, 978, 4, True),
    (2004, "ST1009", "billing_area", 1210, 1228, 1510, 1, False),
]


def ts(offset):
    return (BASE + timedelta(seconds=offset)).isoformat(timespec="microseconds")


def person_by_track(track):
    for person in PEOPLE:
        if person["track"] == track:
            return person
    raise KeyError(track)


def entry_exit_events():
    for person in PEOPLE:
        for event_type, offset in (("entry", person["offset"]), ("exit", person["exit"])):
            yield {
                "event_type": event_type,
                "id_token": person["token"],
                "store_code": person["store"].replace("ST", "store_"),
                "camera_id": person["camera"],
                "event_timestamp": ts(offset),
                "is_staff": person["staff"],
                "gender_pred": person["gender"],
                "age_pred": person["age"],
                "age_bucket": person["bucket"],
                "is_face_hidden": person["hidden"],
                "group_id": person["group"],
                "group_size": person["group_size"],
            }


def zone_events():
    for track, store, camera, zone_id, zone_name, zone_type, enter, exit_, x, y in ZONE_VISITS:
        person = person_by_track(track)
        for event_type, offset in (("zone_entered", enter), ("zone_exited", exit_)):
            yield {
                "event_type": event_type,
                "track_id": track,
                "store_id": store,
                "camera_id": camera,
                "zone_id": zone_id,
                "zone_name": zone_name,
                "zone_type": zone_type,
                "is_revenue_zone": "Yes" if zone_type in {"SHELF", "DISPLAY", "SERVICE", "BILLING"} else "No",
                "event_time": ts(offset),
                "zone_hotspot_x": float(x + (3 if event_type.endswith("exited") else 0)),
                "zone_hotspot_y": float(y + (2 if event_type.endswith("exited") else 0)),
                "gender": person["gender"],
                "age": person["age"],
                "age_bucket": person["bucket"],
            }


def queue_events():
    for track, store, camera, join, served, exit_, position, abandoned in QUEUES:
        person = person_by_track(track)
        wait_seconds = (exit_ - join) if abandoned else (served - join)
        yield {
            "queue_event_id": str(uuid5(NAMESPACE_URL, f"{store}-{track}-{join}-{exit_}")),
            "event_type": "queue_abandoned" if abandoned else "queue_completed",
            "track_id": track,
            "store_id": store,
            "camera_id": camera,
            "zone_id": f"{store}_Z_BILLING_01",
            "zone_name": "Billing Counter Queue",
            "zone_type": "BILLING",
            "is_revenue_zone": "Yes",
            "queue_join_ts": ts(join),
            "queue_served_ts": None if served is None else ts(served),
            "queue_exit_ts": ts(exit_),
            "wait_seconds": int(wait_seconds),
            "queue_position_at_join": position,
            "abandoned": abandoned,
            "zone_hotspot_x": 615.0 if store == "ST1008" else 520.0,
            "zone_hotspot_y": 188.0 if store == "ST1008" else 310.0,
            "gender": person["gender"],
            "age": person["age"],
            "age_bucket": person["bucket"],
        }


def sort_key(event):
    return event.get("event_timestamp") or event.get("event_time") or event.get("queue_join_ts")


def build_events():
    events = list(entry_exit_events()) + list(zone_events()) + list(queue_events())
    return sorted(events, key=sort_key)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="event_log.jsonl")
    args = parser.parse_args(argv)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as handle:
        for event in build_events():
            handle.write(json.dumps(event, separators=(",", ":"), ensure_ascii=False) + "\n")
    print(f"wrote {len(build_events())} events to {output}")


if __name__ == "__main__":
    main()
