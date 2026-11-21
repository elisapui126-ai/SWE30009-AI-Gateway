"""Start PHP, run the existing Selenium suite, generate evidence, and clean up."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from generate_report import generate

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New evidence directory")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    run = output / "run"  # The Selenium script creates this new directory itself.
    start, server, code, problem = time.perf_counter(), None, 2, ""
    csv_path = ROOT / "tests/test_cases.csv"
    planned = 0
    try:
        with csv_path.open(encoding="utf-8-sig", newline="") as handle:
            planned = sum(1 for _ in csv.DictReader(handle))
        php = shutil.which("php")
        if not php:
            raise RuntimeError("PHP is not on PATH. Complete the setup-php step first.")
        # Fail instead of accidentally testing an unrelated server already on port 8000.
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 8000))
        with (output / "php-server.log").open("w", encoding="utf-8") as server_log:
            # An argument list preserves Windows paths with spaces. No Bash-specific '&'.
            server = subprocess.Popen([php, "-S", "127.0.0.1:8000", "-t", str(ROOT / "app")],
                                      cwd=ROOT, stdout=server_log, stderr=subprocess.STDOUT)
            try:
                deadline = time.monotonic() + 30
                while True:
                    if server.poll() is not None:
                        raise RuntimeError("PHP exited before readiness. Inspect php-server.log.")
                    try:
                        with urllib.request.urlopen("http://127.0.0.1:8000/menu.php", timeout=2) as response:
                            page = response.read().decode("utf-8")
                            if response.status == 200 and 'id="usage-form"' in page:
                                break
                    except (urllib.error.URLError, TimeoutError):
                        pass
                    if time.monotonic() >= deadline:
                        raise RuntimeError("PHP menu was not ready within 30 seconds.")
                    time.sleep(0.25)
                print("PHP server ready. Running CSV-driven Selenium tests.", flush=True)
                code = subprocess.run([sys.executable, str(ROOT / "tests/run_selenium.py"),
                                       "--headless", "--output", str(run)], cwd=ROOT,
                                      timeout=1200).returncode
                if code and not (run / "results.json").is_file():
                    problem = f"Selenium process exited with code {code} before saving results."
            finally:
                server.terminate()
                try:
                    server.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
    except Exception as exc:
        problem, code = f"{type(exc).__name__}: {exc}", 2
        print("CI ERROR: " + problem, flush=True)
    source = run / "results.json"
    run.mkdir(exist_ok=True)
    if source.is_file():
        payload = json.loads(source.read_text(encoding="utf-8"))
        if problem:
            payload["summary"]["fatal_error"] = problem
    else:
        # Missing results are an incomplete run, never a fabricated pass.
        payload = {"started_utc": datetime.now(timezone.utc).isoformat(),
                   "platform": platform.platform(), "python": platform.python_version(),
                   "url": "http://127.0.0.1:8000/menu.php", "results": [],
                   "summary": {"planned": planned, "executed": 0, "passed": 0,
                               "failed": 0, "errors": 0, "seconds": 0,
                               "fatal_error": problem or "No Selenium results were produced."}}
        code = code or 2
    payload["ci"] = {"runner_os": os.getenv("RUNNER_OS", platform.system()),
                     "commit": os.getenv("GITHUB_SHA", "local"),
                     "run_id": os.getenv("GITHUB_RUN_ID", "local"),
                     "attempt": os.getenv("GITHUB_RUN_ATTEMPT", "local"),
                     "browser": os.getenv("CHROME_VERSION", "See console.log"),
                     "driver": os.getenv("CHROMEDRIVER_VERSION", "See workflow setup logs"),
                     "csv_sha256": hashlib.sha256(csv_path.read_bytes()).hexdigest() if csv_path.is_file() else "missing",
                     "orchestration_seconds": round(time.perf_counter() - start, 3)}
    source.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print("HTML report: " + str(generate(source)), flush=True)
    s = payload["summary"]
    if s["fatal_error"] or not s["executed"] or s["passed"] != s["planned"]:
        code = code or 1
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
            summary.write(f"## AI Gateway — {payload['ci']['runner_os']}\n\n"
                          f"Executed {s['executed']}/{s['planned']} | PASS {s['passed']} | "
                          f"FAIL {s['failed']} | ERROR {s['errors']} | {s['seconds']}s\n\n"
                          "Download the workflow artifact and open `run/report.html`.\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
