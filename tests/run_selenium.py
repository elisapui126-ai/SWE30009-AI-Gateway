"""CSV-driven browser tests. Run from the project root: python tests/run_selenium.py"""
from __future__ import annotations

import argparse
import base64
import csv
import json
import math
import os
import platform
import re
import sys
import time
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

ROOT = Path(__file__).resolve().parents[1]
# Column, HTML input/row identifier, expected visible model name.
MODELS = [
    ("gpt_4_1_tokens", "gpt-4-1", "GPT-4.1"),
    ("gpt_4_1_mini_tokens", "gpt-4-1-mini", "GPT-4.1 mini"),
    ("gpt_4_1_nano_tokens", "gpt-4-1-nano", "GPT-4.1 nano"),
    ("gpt_6_1_sol_tokens", "gpt-6-1-sol", "GPT-6.1 Sol"),
    ("claude_sonnet_4_5_tokens", "claude-sonnet-4-5", "Claude Sonnet 4.5"),
    ("claude_haiku_4_5_tokens", "claude-haiku-4-5", "Claude Haiku 4.5"),
    ("gemini_2_5_flash_tokens", "gemini-2-5-flash", "Gemini 2.5 Flash"),
    ("gemini_2_5_pro_tokens", "gemini-2-5-pro", "Gemini 2.5 Pro"),
]
MONEY_FIELDS = {
    "subtotal": "expected_subtotal",
    "discount": "expected_discount",
    "taxable-subtotal": "expected_taxable_subtotal",
    "sst": "expected_sst",
    "total-amount": "expected_total",
    "rounding-adjustment": "expected_rounding_adjustment",
}


def configure_console() -> bool:
    """Use UTF-8 and enable ANSI colours when the actual terminal supports them."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if os.getenv("NO_COLOR") is not None or not sys.stdout.isatty():
        return False
    if platform.system() != "Windows":
        return True
    try:
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetStdHandle.argtypes = [wintypes.DWORD]
        kernel.GetStdHandle.restype = wintypes.HANDLE
        kernel.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        kernel.GetConsoleMode.restype = wintypes.BOOL
        kernel.SetConsoleMode.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel.SetConsoleMode.restype = wintypes.BOOL
        handle = kernel.GetStdHandle(wintypes.DWORD(-11))
        mode = wintypes.DWORD()
        return bool(kernel.GetConsoleMode(handle, ctypes.byref(mode))
                    and kernel.SetConsoleMode(handle, mode.value | 0x0004))
    except (AttributeError, OSError):
        return False


def console_message(message: str, status: str | None, use_colour: bool) -> str:
    if status is None:
        return message
    icons = {"PASS": "✅", "FAIL": "❌", "ERROR": "⚠"}
    colours = {"PASS": "\033[32m", "FAIL": "\033[31m", "ERROR": "\033[33m"}
    icon = icons[status]
    try:
        icon.encode(getattr(sys.stdout, "encoding", None) or "utf-8")
    except (UnicodeEncodeError, LookupError):
        icon = f"[{status}]"
    line = f"{icon} {message}"
    return colours[status] + line + "\033[0m" if use_colour else line


def load_cases(path: Path) -> list[dict]:
    required = {"test_id", "description", "batch_api", *MONEY_FIELDS.values()}
    required.update(column for column, _, _ in MODELS)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("CSV is missing required columns. Use tests/test_cases.csv.")
        cases = list(reader)
    if len(cases) != 10:
        raise ValueError(f"Expected exactly 10 CSV cases, found {len(cases)}.")
    seen = set()
    for case in cases:
        if None in case or any(value is None for value in case.values()):
            raise ValueError("CSV row has missing or extra cells.")
        case_id = case["test_id"]
        if not re.fullmatch(r"TC\d{2}", case_id) or case_id in seen:
            raise ValueError(f"Invalid or duplicate test ID: {case_id!r}")
        seen.add(case_id)
        if case["batch_api"] not in {"0", "1"}:
            raise ValueError(f"{case_id}: batch_api must be 0 or 1.")
        for column, _, _ in MODELS:
            value = case[column]
            if not re.fullmatch(r"[0-9]+", value) or not 0 <= int(value) <= 1_000_000:
                raise ValueError(f"{case_id}: invalid functional-test input in {column}.")
        for column in MONEY_FIELDS.values():
            if not re.fullmatch(r"-?[0-9]+\.[0-9]{2}", case[column]):
                raise ValueError(f"{case_id}: {column} must have two decimal places.")
    return cases


def parse_money(text: str) -> Decimal:
    cleaned = text.replace("RM", "").replace(",", "").replace("−", "-")
    cleaned = "".join(cleaned.split())
    try:
        amount = Decimal(cleaned)
    except InvalidOperation as exc:
        raise AssertionError(f"Unreadable monetary value: {text!r}") from exc
    if not amount.is_finite():
        raise AssertionError(f"Non-finite monetary value: {text!r}")
    return amount


def create_driver(headless: bool):
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1050")
    options.add_argument("--disable-dev-shm-usage")
    if os.getenv("CI", "").lower() == "true" and platform.system() == "Linux":
        options.add_argument("--no-sandbox")
    if os.getenv("CHROME_BINARY"):
        options.binary_location = os.environ["CHROME_BINARY"]
    driver = webdriver.Chrome(options=options)  # Selenium Manager locates the driver.
    driver.set_window_size(1440, 1050)
    driver.set_page_load_timeout(25)
    return driver


def exercise_case(driver, url: str, case: dict, observed: dict) -> None:
    wait = WebDriverWait(driver, 10)
    driver.get(url)  # Fresh form for EVERY case, including after a failed case.
    wait.until(EC.visibility_of_element_located((By.ID, "usage-form")))
    inputs = driver.find_elements(By.CSS_SELECTOR, "#model-list .token-input")
    if len(inputs) != len(MODELS):
        raise AssertionError(f"Expected 8 usage fields, found {len(inputs)}.")
    for column, model_id, _ in MODELS:
        field = driver.find_element(By.ID, f"usage-{model_id}")
        field.clear()
        field.send_keys(case[column])
    enabled = case["batch_api"] == "1"
    checkbox = driver.find_element(By.ID, "batch-api")
    if checkbox.is_selected() != enabled:
        driver.find_element(By.CSS_SELECTOR, "label[for='batch-api']").click()
    if checkbox.is_selected() != enabled:
        raise AssertionError("Batch checkbox did not reach the requested state.")
    wait.until(EC.element_to_be_clickable((By.ID, "calculate-usage"))).click()
    wait.until(lambda d: d.find_elements(By.ID, "total-amount") or d.find_elements(By.ID, "form-error"))
    errors = driver.find_elements(By.ID, "form-error")
    if errors:
        raise AssertionError("Valid CSV input was rejected: " + errors[0].text)
    wait.until(EC.visibility_of_element_located((By.ID, "total-amount")))
    mismatches = []
    for element_id, column in MONEY_FIELDS.items():
        elements = driver.find_elements(By.ID, element_id)
        if element_id == "rounding-adjustment" and not elements:
            actual = Decimal("0.00")
        elif len(elements) != 1:
            raise AssertionError(f"Expected one #{element_id}, found {len(elements)}.")
        else:
            actual = parse_money(elements[0].text)  # Visible text, not internal data attributes.
        observed[column] = str(actual)
        expected = Decimal(case[column])
        if element_id == "discount":
            expected = -expected  # CSV stores savings as a positive amount.
        if actual != expected:
            mismatches.append(f"{element_id}: expected {expected:.2f}, got {actual:.2f}")
    expected_models = {model_id: (int(case[column]), name) for column, model_id, name in MODELS if int(case[column]) > 0}
    rows = driver.find_elements(By.CSS_SELECTOR, "#model-breakdown tbody .used-model-row")
    actual_ids = [row.get_attribute("data-model-id") for row in rows]
    if len(rows) != len(expected_models) or set(actual_ids) != set(expected_models):
        mismatches.append(f"Used-model rows: expected {list(expected_models)}, got {actual_ids}")
    line_sum = Decimal("0.00")
    for row in rows:
        model_id = row.get_attribute("data-model-id")
        line_sum += parse_money(row.find_element(By.CSS_SELECTOR, ".line-subtotal").text)
        if model_id in expected_models:
            tokens, name = expected_models[model_id]
            if row.find_element(By.CSS_SELECTOR, ".model-name").text != name:
                mismatches.append(f"{model_id}: incorrect model name")
            actual_tokens = int(row.find_element(By.CSS_SELECTOR, ".line-tokens").text.replace(",", ""))
            if actual_tokens != tokens:
                mismatches.append(f"{model_id}: expected {tokens} tokens, got {actual_tokens}")
    adjustment = Decimal(observed["expected_rounding_adjustment"])
    taxable = Decimal(case["expected_taxable_subtotal"])
    if line_sum + adjustment != taxable:
        mismatches.append("Displayed model subtotals plus adjustment do not reconcile.")
    if parse_money(driver.find_element(By.ID, "breakdown-subtotal").text) != taxable:
        mismatches.append("Table subtotal differs from expected taxable subtotal.")
    if mismatches:
        raise AssertionError("; ".join(mismatches))


def screenshot(driver, path: Path) -> str:
    try:
        size = driver.execute_cdp_cmd("Page.getLayoutMetrics", {})["cssContentSize"]
        result = driver.execute_cdp_cmd("Page.captureScreenshot", {
            "format": "png", "captureBeyondViewport": True, "fromSurface": True,
            "clip": {"x": 0, "y": 0, "width": math.ceil(size["width"]),
                     "height": math.ceil(size["height"]), "scale": 1},
        })
        path.write_bytes(base64.b64decode(result["data"]))
        return "full-page"
    except WebDriverException:
        if not driver.save_screenshot(str(path)):
            raise RuntimeError("Screenshot capture failed.")
        return "viewport fallback"


def main() -> int:
    use_colour = configure_console()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=os.getenv("BASE_URL", "http://127.0.0.1:8000/menu.php"))
    parser.add_argument("--csv", type=Path, default=ROOT / "tests/test_cases.csv")
    parser.add_argument("--headless", action="store_true", default=os.getenv("CI", "").lower() == "true")
    parser.add_argument("--output", type=Path, help="New directory for this run; must not already exist")
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    output = args.output or ROOT / "reports" / f"run_{stamp}"
    output.mkdir(parents=True, exist_ok=False)  # Never mix new results with an older run.
    (output / "screenshots").mkdir()
    records, cases, fatal_error = [], [], ""
    driver = None
    suite_start = time.perf_counter()
    with (output / "console.log").open("w", encoding="utf-8") as log:
        def emit(message, status=None):
            print(console_message(message, status, use_colour), flush=True)
            # Keep files portable: no emoji prefixes or ANSI escape sequences.
            log.write(message + "\n")
            log.flush()
        emit(f"AI Gateway Selenium tests | {platform.system()} | {args.url}")
        try:
            cases = load_cases(args.csv)
            driver = create_driver(args.headless)
            emit(f"Browser: {driver.capabilities.get('browserName')} {driver.capabilities.get('browserVersion')}")
            for case in cases:
                start = time.perf_counter()
                record = {"test_id": case["test_id"], "description": case["description"],
                          "status": "PASS", "expected_total": case["expected_total"],
                          "actual_total": "", "reason": "", "screenshot": "", "observed": {}}
                try:
                    if driver is None:
                        driver = create_driver(args.headless)
                    exercise_case(driver, args.url, case, record["observed"])
                except AssertionError as exc:
                    record.update(status="FAIL", reason=str(exc))
                except Exception as exc:
                    record.update(status="ERROR", reason=f"{type(exc).__name__}: {exc}")
                record["actual_total"] = record["observed"].get("expected_total", "unavailable")
                if driver is not None:
                    image_path = output / "screenshots" / f"{case['test_id']}_{record['status']}.png"
                    try:
                        record["screenshot_type"] = screenshot(driver, image_path)
                        record["screenshot"] = str(image_path.relative_to(output)).replace("\\", "/")
                    except Exception as exc:
                        record["reason"] += f" Screenshot error: {type(exc).__name__}: {exc}"
                        if record["status"] == "PASS":
                            record["status"] = "ERROR"
                record["seconds"] = round(time.perf_counter() - start, 3)
                records.append(record)
                emit(f"{record['test_id']} {record['status']:<5} | expected RM {record['expected_total']} | actual RM {record['actual_total']} | {record['seconds']:.3f}s", record["status"])
                if record["reason"]:
                    emit("  " + record["reason"])
                if record["screenshot"]:
                    emit(f"  Screenshot: {record['screenshot']} ({record['screenshot_type']})")
                # Restart a broken/timed-out browser before the next case.
                if record["status"] == "ERROR" and driver is not None:
                    try:
                        driver.quit()
                    except WebDriverException:
                        pass
                    driver = None
        except Exception as exc:
            fatal_error = f"{type(exc).__name__}: {exc}"
            emit("SETUP ERROR: " + fatal_error, "ERROR")
        finally:
            if driver is not None:
                try:
                    driver.quit()
                except WebDriverException as exc:
                    emit(f"Browser cleanup warning: {exc}")
        summary = {"planned": len(cases), "executed": len(records),
                   "passed": sum(r["status"] == "PASS" for r in records),
                   "failed": sum(r["status"] == "FAIL" for r in records),
                   "errors": sum(r["status"] == "ERROR" for r in records),
                   "seconds": round(time.perf_counter() - suite_start, 3), "fatal_error": fatal_error}
        all_passed = bool(cases) and summary["passed"] == len(cases) and not fatal_error
        summary_status = "PASS" if all_passed else ("ERROR" if fatal_error or summary["errors"] else "FAIL")
        emit(f"SUMMARY | executed {summary['executed']}/{summary['planned']} | PASS {summary['passed']} | FAIL {summary['failed']} | ERROR {summary['errors']} | {summary['seconds']:.3f}s", summary_status)
        emit("Evidence directory: " + str(output.resolve()))
    payload = {"started_utc": stamp, "platform": platform.platform(), "python": platform.python_version(),
               "url": args.url, "summary": summary, "results": records}
    (output / "results.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    with (output / "results.csv").open("w", encoding="utf-8", newline="") as handle:
        columns = ["test_id", "description", "status", "expected_total", "actual_total", "seconds", "reason", "screenshot"]
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)
    return 2 if fatal_error else int(summary["passed"] != len(cases) or not cases)


if __name__ == "__main__":
    sys.exit(main())
