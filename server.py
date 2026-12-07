"""Minimal standard-library HTTP API for the job feed."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search


class JobHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/jobs":
            self.send_error(404, "Not found")
            return
        params = parse_qs(parsed.query)
        city = params.get("city", [None])[0]
        role = params.get("q", [None])[0]
        fresher_only = params.get("fresher_only", ["true"])[0].casefold() not in {
            "false", "0", "no"
        }
        jobs = search(load("data/jobs.json"), city=city,
                      role_contains=role, fresher_only=fresher_only)
        payload = json.dumps(jobs).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


import os
if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    HTTPServer(("0.0.0.0", port), JobHandler).serve_forever()
