"""Local server implemented with the Python standard library."""
import hashlib
import json
import traceback
from dataclasses import asdict
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import progress, schema, storage
from .core import runner
from .core.timetable import Timetable

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "app" / "static"
CASES = ROOT / "data" / "testcases"
SAMPLES = ROOT / "data" / "samples"
TIME_LIMIT = 20.0
MAX_BODY = 2_000_000


def data_hash(data):
    core = {k: data.get(k) for k in ("rooms", "instructors", "courses")}
    return hashlib.sha256(json.dumps(core, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load_cases():
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(CASES.glob("*.json"))]


def find_sample(data):
    """Return a prepared sample only when the input matches a test case exactly."""
    path = SAMPLES / f"{data_hash(data)[:16]}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def run_solver(data):
    try:
        problem = schema.load_problem(data)
    except schema.ValidationError as e:
        return {"status": "invalid", "errors": e.errors}
    try:
        result, _ = runner.solve(problem, "recursive", TIME_LIMIT)
        out = asdict(result)
        if result.status == "solved":
            out["sessions"] = [asdict(s) for s in Timetable.build_sessions(problem)]
            out["violations"] = Timetable.validate_solution(problem, result.placements)
        return out
    except NotImplementedError as e:
        return {"status": "not_implemented", "task": str(e), "sample": find_sample(data)}
    except Exception as e:  # Show student-code errors in the interface.
        traceback.print_exc()
        return {"status": "error", "message": f"{type(e).__name__}: {e}"}


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map,
                      ".js": "text/javascript; charset=utf-8", ".woff2": "font/woff2"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def log_message(self, fmt, *args):
        pass

    def _json(self, payload, code=200):
        body = json.dumps(payload, ensure_ascii=False, default=list).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _local(self):
        # Block external sites from accessing the local server (DNS rebinding).
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return host in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self._local():
            return self._json({"error": "api_forbidden"}, 403)
        routes = {
            "/api/cases": load_cases,
            "/api/problems": lambda: storage.list_items("problems"),
            "/api/runs": lambda: storage.list_items("runs"),
            "/api/tasks": progress.tasks,
        }
        if self.path in routes:
            return self._json(routes[self.path]())
        return super().do_GET()

    def do_POST(self):
        if not self._local() or not (self.headers.get("Content-Type") or "").startswith("application/json"):
            return self._json({"error": "api_forbidden"}, 403)
        length = int(self.headers.get("Content-Length") or 0)
        if not 0 < length <= MAX_BODY:
            return self._json({"error": "api_bad_size"}, 413)
        try:
            body = json.loads(self.rfile.read(length))
            if self.path == "/api/validate":
                return self._json({"errors": schema.validate(body["data"])})
            if self.path == "/api/solve":
                result = run_solver(body["data"])
                storage.save_run(str(body.get("name") or "-")[:120], body["data"], result)
                return self._json(result)
            if self.path == "/api/problems":
                name = str(body.get("name") or "").strip()[:120]
                if not name:
                    return self._json({"error": "api_name_required"}, 400)
                return self._json({"id": storage.save_problem(name, body["data"], body.get("id"))})
            if self.path == "/api/delete":
                if body.get("table") not in ("problems", "runs"):
                    return self._json({"error": "api_bad_table"}, 400)
                storage.delete(body["table"], int(body["id"]))
                return self._json({"ok": True})
            return self._json({"error": "api_not_found"}, 404)
        except (KeyError, ValueError, TypeError):
            return self._json({"error": "api_bad_request"}, 400)


def serve(port=8000):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Dashboard: http://127.0.0.1:{port}   (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
