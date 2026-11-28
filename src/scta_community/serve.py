"""A local preview: build into dist/, serve it, rebuild when a source file changes.

Production doesn't use this: dist/ is static and any web server (or Traefik in front of one) serves it.
"""
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import build


class Site:
    def __init__(self, out: Path, remote: bool, routes: str):
        self.out, self.remote, self.routes = out, remote, routes
        self.lock = threading.Lock()
        self.stamp: float = -1
        self.files: list[Path] = []

    def _latest(self) -> float:
        return max((f.stat().st_mtime for f in self.files if f.exists()), default=0)

    def ensure_built(self) -> None:
        with self.lock:
            if self.files and self._latest() <= self.stamp:
                return
            report = build.build(self.out, remote=self.remote, routes=self.routes)
            self.files = build.watched_files(report)
            self.stamp = self._latest()
            print(f"built {len(report.pages)} pages into {self.out}" +
                  "".join(f"\n  warning: {w}" for w in report.warnings), flush=True)


class Handler(SimpleHTTPRequestHandler):
    site: Site

    def do_GET(self):
        if self.path in ("/", ""):
            self.send_response(302)
            self.send_header("Location", "/docs/")
            self.end_headers()
            return
        if not os.path.splitext(self.path.split("?")[0])[1]:  # a page, not a file: rebuild if needed
            self.site.ensure_built()
        super().do_GET()

    def log_message(self, fmt, *args):
        pass


def serve(port: int, out: Path, remote: bool = False, catalogue: str = "http://localhost:8020") -> None:
    # Locally each app has its own port: send /docs and /community here, everything else to the catalogue.
    routes = os.environ.get("SCTA_SITE_ROUTES") or (
        f"/docs=http://localhost:{port},/community=http://localhost:{port},/={catalogue}")
    site = Site(out, remote, routes)
    site.ensure_built()
    handler = type("BoundHandler", (Handler,), {"site": site})
    server = ThreadingHTTPServer(("127.0.0.1", port), partial(handler, directory=str(out)))
    print(f"serving http://localhost:{port}/docs/ (links to other apps: {routes})", flush=True)
    server.serve_forever()
