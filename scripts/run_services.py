"""Start database, backend and frontend servers together (Ctrl+C stops all three).

Usage (repo root):  python -B scripts/run_services.py [--refresh]

Ports: database 8100, backend 8000, frontend 8080 (override with FINORA_DB_PORT, FINORA_API_PORT, FINORA_WEB_PORT).
Open http://127.0.0.1:8080/ (or ?shop=MCH-011 for another merchant).
Each server can also run alone; see docs/plans/2026-12-12-service-split-plan.md.
"""
from __future__ import annotations

import os
import secrets
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO_MERCHANTS = "MCH-018,MCH-011"   # the case's demo merchants, listed first in the picker


def wait_for(url: str, name: str, proc: subprocess.Popen, timeout: float = 180.0, *, token=None) -> None:
    request = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'} if token else {})
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise SystemExit(f"{name} exited with code {proc.returncode}")
        try:
            with urllib.request.urlopen(request, timeout=0.5) as resp:
                if resp.status == 200:
                    return
        except OSError:
            time.sleep(0.1)
    raise SystemExit(f"{name} did not answer {url} within {timeout:.0f}s")


def main() -> None:
    db_port = os.environ.setdefault("FINORA_DB_PORT", "8100")
    api_port = os.environ.setdefault("FINORA_API_PORT", "8000")
    web_port = os.environ.setdefault("FINORA_WEB_PORT", "8080")
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8",
           "FINORA_DB_URL": f"http://127.0.0.1:{db_port}", "FINORA_BACKEND_URL": f"http://127.0.0.1:{api_port}"}
    env.setdefault("FINORA_FEATURED", DEMO_MERCHANTS)
    env.setdefault("FINORA_DEMO", "1")
    env.setdefault("FINORA_AI_MODE", "live")
    env.setdefault("AGENT_MODEL", "cx/gpt-6.1-terra")
    # Optional offline bundle, kept out of the application and Git history.
    for name, folder in (("FINORA_OCR_DEPS", "deps"), ("FINORA_OCR_TESSDATA", "tessdata")):
        resource = ROOT / "var" / "policy-ocr" / folder
        if resource.is_dir():
            env.setdefault(name, str(resource))
    if not env.get('FINORA_DB_TOKEN'):
        env['FINORA_DB_TOKEN'] = secrets.token_urlsafe(32)
    if "--refresh" in sys.argv:
        env["FINORA_REFRESH"] = "1"
    node = shutil.which("node")
    if node is None:
        raise SystemExit("node is required for the frontend server")
    procs: list[subprocess.Popen] = []
    try:
        db = subprocess.Popen([sys.executable, "-B", "-m", "database.server"], cwd=ROOT, env=env)
        procs.append(db)
        wait_for(f"http://127.0.0.1:{db_port}/health", "database", db, token=env['FINORA_DB_TOKEN'])
        api = subprocess.Popen([sys.executable, "-B", "-m", "backend.api.server"], cwd=ROOT, env=env)
        procs.append(api)
        wait_for(f"http://127.0.0.1:{api_port}/api/session/accounts", "backend", api, timeout=600)
        web = subprocess.Popen([node, str(ROOT / "src" / "frontend" / "server.mjs")], cwd=ROOT, env=env)
        procs.append(web)
        wait_for(f"http://127.0.0.1:{web_port}/", "frontend", web)
        print(f"\nFinora ready: http://127.0.0.1:{web_port}/\n", flush=True)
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
