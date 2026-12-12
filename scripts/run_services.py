"""Start database, backend and frontend servers together (Ctrl+C stops all three).

Usage (repo root):  python -B scripts/run_services.py [--refresh]

Ports: database 8100, backend 8000, frontend 8080 (override with FINORA_DB_PORT, FINORA_API_PORT, FINORA_WEB_PORT).
Open http://127.0.0.1:8080/ (or ?shop=MCH-011 for another merchant).
Each server can also run alone; see docs/plans/2026-12-12-service-split-plan.md.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO_MERCHANTS = "MCH-018,MCH-011"   # the case's demo merchants, listed first in the picker
# demo account: stores it owns or manages (seeded into the database once)
DEMO_ACCOUNT_STORES = "MCH-018:owner,MCH-011:owner,MCH-003:manager,MCH-005:manager"


def wait_for(url: str, name: str, proc: subprocess.Popen, timeout: float = 180.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise SystemExit(f"{name} exited with code {proc.returncode}")
        try:
            with urllib.request.urlopen(url, timeout=10) as resp:
                if resp.status == 200:
                    return
        except OSError:
            time.sleep(0.3)
    raise SystemExit(f"{name} did not answer {url} within {timeout:.0f}s")


def main() -> None:
    db_port = os.environ.setdefault("FINORA_DB_PORT", "8100")
    api_port = os.environ.setdefault("FINORA_API_PORT", "8000")
    web_port = os.environ.setdefault("FINORA_WEB_PORT", "8080")
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8",
           "FINORA_DB_URL": f"http://127.0.0.1:{db_port}", "FINORA_BACKEND_URL": f"http://127.0.0.1:{api_port}"}
    env.setdefault("FINORA_FEATURED", DEMO_MERCHANTS)
    env.setdefault("FINORA_ACCOUNT_STORES", DEMO_ACCOUNT_STORES)
    if "--refresh" in sys.argv:
        env["FINORA_REFRESH"] = "1"
    node = shutil.which("node")
    if node is None:
        raise SystemExit("node is required for the frontend server")
    procs: list[subprocess.Popen] = []
    try:
        db = subprocess.Popen([sys.executable, "-B", "-m", "database.server"], cwd=ROOT, env=env)
        procs.append(db)
        wait_for(f"http://127.0.0.1:{db_port}/health", "database", db)
        api = subprocess.Popen([sys.executable, "-B", "-m", "backend.api.server"], cwd=ROOT, env=env)
        procs.append(api)
        wait_for(f"http://127.0.0.1:{api_port}/api/health", "backend", api)
        web = subprocess.Popen([node, str(ROOT / "src" / "frontend" / "server.mjs")], cwd=ROOT, env=env)
        procs.append(web)
        wait_for(f"http://127.0.0.1:{web_port}/", "frontend", web)
        with urllib.request.urlopen(f"http://127.0.0.1:{api_port}/api/health", timeout=5) as resp:
            health = json.loads(resp.read())
        print(f"\nFinora ready: http://127.0.0.1:{web_port}/  (backend {health['status']}, "
              f"{health['merchants']} merchants, engine {health['engine_version']})\n", flush=True)
        while all(p.poll() is None for p in procs):
            time.sleep(0.5)
        stopped = next(p for p in procs if p.poll() is not None)
        print(f"a server stopped (exit {stopped.returncode}); shutting down the others", flush=True)
    except KeyboardInterrupt:
        pass
    finally:
        for p in reversed(procs):
            if p.poll() is None:
                p.terminate()
        for p in procs:
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                p.kill()


if __name__ == "__main__":
    main()
