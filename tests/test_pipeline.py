import json
import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from analytics import footfall_summary, queue_summary, zone_summary
from generate_events import build_events
from validate_events import validate_file


class PipelineTests(unittest.TestCase):
    def test_generated_events_are_valid_jsonl(self):
        events = build_events()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            with path.open("w", encoding="utf-8") as handle:
                for event in events:
                    handle.write(json.dumps(event) + "\n")
            self.assertEqual(validate_file(path), len(events))

    def test_staff_and_reentry_are_counted(self):
        summary = footfall_summary(build_events())
        self.assertEqual(summary["staff_excluded"], 2)
        self.assertEqual(summary["re_entries"], 1)
        self.assertEqual(summary["unique_customers"], 10)

    def test_zone_and_queue_analytics(self):
        events = build_events()
        self.assertGreaterEqual(len(zone_summary(events)), 8)
        queue = queue_summary(events)
        self.assertEqual(queue["completed"], 6)
        self.assertEqual(queue["abandoned"], 2)


if __name__ == "__main__":
    unittest.main()
