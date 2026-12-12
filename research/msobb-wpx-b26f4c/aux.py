"""Fixed marker listener inside the researcher's worker container only."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/marker":
            self.send_error(404)
            return
        body = json.dumps({
            "role": os.environ.get("MSOBB_ROLE", "unset"),
            "marker": os.environ.get("MSOBB_PROTECTED_MARKER", "unset"),
            "pod": os.environ.get("WEBSITE_POD_NAME", ""),
        }).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


ThreadingHTTPServer(("0.0.0.0", 9912), Handler).serve_forever()

