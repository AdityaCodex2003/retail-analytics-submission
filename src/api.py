import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from analytics import conversion_summary, filter_events, footfall_summary, load_events, load_pos, queue_summary, zone_summary


class AppState:
    events = []
    pos_rows = []


def json_response(handler, status, payload):
    body = json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        one = lambda key: params.get(key, [None])[0]

        if parsed.path == "/health":
            json_response(self, 200, {"status": "ok", "events": len(AppState.events), "pos_rows": len(AppState.pos_rows)})
        elif parsed.path == "/events":
            rows = filter_events(AppState.events, event_type=one("event_type"), store_id=one("store_id"), camera_id=one("camera_id"))
            limit = int(one("limit") or 100)
            json_response(self, 200, {"count": len(rows), "events": rows[:limit]})
        elif parsed.path == "/analytics/footfall":
            json_response(self, 200, footfall_summary(AppState.events))
        elif parsed.path == "/analytics/zones":
            json_response(self, 200, {"zones": zone_summary(AppState.events)})
        elif parsed.path == "/analytics/queue":
            json_response(self, 200, queue_summary(AppState.events))
        elif parsed.path == "/analytics/conversion":
            json_response(self, 200, {"stores": conversion_summary(AppState.events, AppState.pos_rows)})
        else:
            json_response(self, 404, {"error": "not_found"})

    def log_message(self, fmt, *args):
        return


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--events", default="event_log.jsonl")
    parser.add_argument("--pos", default="")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)

    AppState.events = load_events(args.events)
    AppState.pos_rows = load_pos(args.pos)
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"serving {len(AppState.events)} events on http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
