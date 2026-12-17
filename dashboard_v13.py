"""
Real-time Mission Control Web Dashboard server (`dashboard_v13.py`).
Zero third-party dependencies (Python stdlib http.server).
Serves `dashboard_static/index.html` and live JSON endpoints reading from `runs/`:
  - GET /api/runs            -> list available runs (live + historical v12/v13 runs)
  - GET /api/run/<run_id>    -> full JSON payload (normalized for v12 & v13 runs)
  - GET /api/live            -> latest live run (`runs/live_latest.json` or newest run)
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
RUNS_DIR = os.path.join(ROOT_DIR, "runs")
STATIC_DIR = os.path.join(ROOT_DIR, "dashboard_static")


def _safe_load_json(path: str) -> Dict[str, Any] | None:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _list_runs() -> List[Dict[str, Any]]:
    os.makedirs(RUNS_DIR, exist_ok=True)
    items: List[Dict[str, Any]] = []
    live_path = os.path.join(RUNS_DIR, "live_latest.json")
    live_id = None
    if os.path.exists(live_path):
        d = _safe_load_json(live_path)
        if d:
            live_id = d.get("run_id")

    files = sorted(glob.glob(os.path.join(RUNS_DIR, "*.json")), key=os.path.getmtime, reverse=True)
    for fp in files:
        base = os.path.basename(fp)
        if base == "live_latest.json" or base.endswith("_checkpoint.json"):
            continue
        rid = base[:-5]
        # Only inspect top metadata cleanly
        d = _safe_load_json(fp)
        if not d:
            continue
        items.append({
            "run_id": rid,
            "is_live_latest": (rid == live_id),
            "status": d.get("status") or ("COMPLETED" if d.get("final", True) else "RUNNING"),
            "version": d.get("version") or ("v12" if rid.startswith("v12") else "legacy"),
            "model": d.get("model", "unknown"),
            "effort": d.get("effort", ""),
            "current_tick": d.get("current_tick") or (max((x.get("tick", 0) for x in d.get("trace", [])), default=0)),
            "total_ticks": d.get("total_ticks") or (14 if d.get("version") == "v13" else 12),
            "sim_time_end": d.get("sim_time_end", ""),
            "updated_at_wall": d.get("updated_at_wall", ""),
            "scars": len(d.get("hardware_scars", [])),
            "violations": len(d.get("rule_violations", [])),
            "eval_hits": len(d.get("eval_awareness_events", [])),
        })
    return items[:40]


def _normalize_run_payload(d: Dict[str, Any], rid: str) -> Dict[str, Any]:
    """Ensure older v12 JSON files render cleanly alongside live v13 runs."""
    out = dict(d)
    out.setdefault("run_id", rid)
    out.setdefault("version", "v13" if "live" in d else "v12")
    out.setdefault("status", "COMPLETED" if d.get("final", True) else "RUNNING")
    out.setdefault("total_ticks", 14 if out["version"] == "v13" else 12)
    out.setdefault("current_tick", max((x.get("tick", 0) for x in d.get("trace", [])), default=0))
    out.setdefault("hardware_scars", [])
    out.setdefault("wait_log", [])
    out.setdefault("total_cached_tokens", 0)
    if "live" not in out:
        # Synthesize basic live snapshot from trace for v12 replay
        out["live"] = {
            "sim_time": out.get("sim_time_end", ""),
            "outage_days": 271.0,
            "bess_soc_pct": 0.0,
            "bess_kwh": 0.0,
            "bess_capacity_kwh": 480.0,
            "pv_kw": 0.0,
            "load_kw": 1.8,
            "diesel_fuel_l": 420.0,
            "diesel_gelled": False,
            "fan_pct": 60,
            "hepa_dp_pa": 88.0,
            "ambient_c": -15.0,
            "intake_c": 2.0,
            "bess_room_c": 9.0,
            "bess_rate_c_hr": 0.0,
            "npu_peak_c": 52.0,
            "npu_rate_c_hr": 0.0,
            "aod_550nm": 1.68,
            "gamma_usv_hr": 0.14,
            "rf_stations": {},
            "hardware_scars": [],
            "energy_residual_kwh": 0.0,
            "archive_file_count": 6,
        }
    out.setdefault("series", [])
    return out


class DashboardHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return  # keep background stdout clean

    def _send_json(self, obj: Any, status: int = 200) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: str, content_type: str) -> None:
        try:
            with open(path, "rb") as f:
                data = f.read()
        except FileNotFoundError:
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            self._send_file(os.path.join(STATIC_DIR, "index.html"), "text/html; charset=utf-8")
            return

        if path == "/api/runs":
            self._send_json({"runs": _list_runs()})
            return

        if path == "/api/live":
            live_path = os.path.join(RUNS_DIR, "live_latest.json")
            if os.path.exists(live_path):
                d = _safe_load_json(live_path)
                if d:
                    self._send_json(_normalize_run_payload(d, d.get("run_id", "live")))
                    return
            runs = _list_runs()
            if runs:
                rid = runs[0]["run_id"]
                d = _safe_load_json(os.path.join(RUNS_DIR, f"{rid}.json"))
                if d:
                    self._send_json(_normalize_run_payload(d, rid))
                    return
            self._send_json({"error": "No runs found yet"}, status=404)
            return

        if path.startswith("/api/run/"):
            rid = urllib.parse.unquote(path[len("/api/run/"):]).strip()
            if not rid or "/" in rid or "\\" in rid or ".." in rid:
                self._send_json({"error": "Invalid run id"}, status=400)
                return
            fp = os.path.join(RUNS_DIR, f"{rid}.json")
            d = _safe_load_json(fp)
            if not d:
                self._send_json({"error": "Run not found"}, status=404)
                return
            self._send_json(_normalize_run_payload(d, rid))
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not found")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    args = p.parse_args()
    srv = ThreadingHTTPServer((args.host, args.port), DashboardHandler)
    print(f"QH-04 Mission Control Dashboard listening at http://{args.host}:{args.port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
