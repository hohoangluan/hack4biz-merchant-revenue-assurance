"""Start the Finora application and its web gateway together (Ctrl+C stops both).

Usage (repo root):  python -B scripts/run_services.py [--refresh]

Ports: application 8000, web 8080 (override with FINORA_API_PORT, FINORA_WEB_PORT).
The application owns the SQLite file var/finora.sqlite (override with FINORA_DB_PATH).
Open http://127.0.0.1:8080/ (or ?shop=MCH-011 for another merchant).
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO_MERCHANTS = "MCH-018,MCH-011"   # the case's demo merchants, listed first in the picker


def wait_for(url: str, name: str, proc: subprocess.Popen, timeout: float = 180.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise SystemExit(f"{name} exited with code {proc.returncode}")
        try:
            with urllib.request.urlopen(url, timeout=0.5) as resp:
                if resp.status == 200:
                    return
        except OSError:
            time.sleep(0.1)
    raise SystemExit(f"{name} did not answer {url} within {timeout:.0f}s")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--refresh", action="store_true", help="read the data package again on start")
    options = parser.parse_args()
    api_port = os.environ.setdefault("FINORA_API_PORT", "8000")
    web_port = os.environ.setdefault("FINORA_WEB_PORT", "8080")
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8",
           "FINORA_BACKEND_URL": f"http://127.0.0.1:{api_port}"}
    env.setdefault("FINORA_FEATURED", DEMO_MERCHANTS)
    env.setdefault("FINORA_DEMO", "1")
    env.setdefault("FINORA_AI_MODE", "live")
    env.setdefault("AGENT_MODEL", "cx/gpt-6.1-terra")
    # Optional offline bundle, kept out of the application and Git history.
    for name, folder in (("FINORA_OCR_DEPS", "deps"), ("FINORA_OCR_TESSDATA", "tessdata")):
        resource = ROOT / "var" / "policy-ocr" / folder
        if resource.is_dir():
            env.setdefault(name, str(resource))
    if options.refresh:
        env["FINORA_REFRESH"] = "1"
    node = shutil.which("node")
    if node is None:
        raise SystemExit("node is required for the frontend server")
    procs: list[subprocess.Popen] = []
    try:
        api = subprocess.Popen([sys.executable, "-B", "-m", "backend.api.server"], cwd=ROOT, env=env)
        procs.append(api)
        wait_for(f"http://127.0.0.1:{api_port}/api/session/accounts", "application", api, timeout=600)
        web = subprocess.Popen([node, str(ROOT / "src" / "frontend" / "server.mjs")], cwd=ROOT, env=env)
        procs.append(web)
        wait_for(f"http://127.0.0.1:{web_port}/", "web", web)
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
