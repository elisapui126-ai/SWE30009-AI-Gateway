"""Build a self-contained HTML report from a real run_selenium.py results.json."""
from __future__ import annotations

import argparse
import base64
import html
import json
from pathlib import Path


def esc(value):
    return html.escape(str(value), quote=True)


def generate(source: Path, destination: Path | None = None) -> Path:
    data = json.loads(source.read_text(encoding="utf-8"))
    summary, rows = data["summary"], data["results"]
    counts = {state: sum(r["status"] == state for r in rows)
              for state in ("PASS", "FAIL", "ERROR")}
    # Refuse to publish a misleading summary if the input is inconsistent.
    if any(r["status"] not in counts for r in rows):
        raise ValueError("Unknown test status in results.json")
    if (summary["executed"] != len(rows)
            or summary["passed"] != counts["PASS"]
            or summary["failed"] != counts["FAIL"]
            or summary["errors"] != counts["ERROR"]
            or summary["planned"] < len(rows)):
        raise ValueError("Summary does not match test records")
    complete = (bool(rows) and summary["planned"] == len(rows)
                and counts["PASS"] == len(rows) and not summary["fatal_error"])
    status = "PASS" if complete else "INCOMPLETE" if summary["fatal_error"] or not rows else "ATTENTION"
    longest = max([float(r["seconds"]) for r in rows] + [0.001])
    body, details = [], []
    for row in rows:
        state = row["status"]
        body.append(f'<tr><th>{esc(row["test_id"])}</th><td>{esc(row["description"])}</td>'
                    f'<td><span class="tag {state}">{state}</span></td>'
                    f'<td>RM {esc(row["expected_total"])}</td><td>{esc(row["actual_total"])}</td>'
                    f'<td>{float(row["seconds"]):.3f}s<div class="track"><div class="bar {state}" '
                    f'style="width:{float(row["seconds"])/longest*100:.2f}%"></div></div></td></tr>')
        evidence = ""
        if row.get("screenshot"):
            picture = (source.parent / row["screenshot"]).resolve()
            if not picture.is_relative_to(source.parent.resolve()):
                raise ValueError("Screenshot must be within the run directory")
            if picture.is_file():
                encoded = base64.b64encode(picture.read_bytes()).decode("ascii")
                evidence = f'<img alt="{esc(row["test_id"])} browser evidence" src="data:image/png;base64,{encoded}">'
            else:
                evidence = '<p>Referenced screenshot is missing.</p>'
        details.append(f'<details><summary>{esc(row["test_id"])} · {state} · Evidence and observations</summary>'
                       f'<p>{esc(row.get("reason") or "No assertion failure or execution error recorded.")}</p>'
                       f'<pre>{esc(json.dumps(row.get("observed", {}), indent=2))}</pre>{evidence}</details>')
    findings = [f'<li><strong>{esc(r["test_id"])}</strong>: {esc(r.get("reason") or "No reason recorded")}</li>'
                for r in rows if r["status"] != "PASS"]
    if summary["fatal_error"]:
        findings.insert(0, f'<li>Setup / suite error: {esc(summary["fatal_error"])}</li>')
    if summary["planned"] > len(rows):
        findings.append(f'<li>{summary["planned"] - len(rows)} planned cases were not executed.</li>')
    metadata = {key: data.get(key, "unavailable") for key in ("started_utc", "platform", "python", "url")}
    metadata.update(data.get("ci", {}))
    metadata_html = "".join(f'<dt>{esc(key)}</dt><dd>{esc(value)}</dd>' for key, value in metadata.items())
    cards = "".join(f'<div class="card"><span>{label}</span><strong>{value}</strong></div>' for label, value in [
        ("Planned", summary["planned"]), ("Executed", summary["executed"]),
        ("Passed", counts["PASS"]), ("Failed", counts["FAIL"]), ("Errors", counts["ERROR"]),
        ("Suite time", f'{float(summary["seconds"]):.3f}s')])
    document = f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI Gateway · Test report</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f2f6f7;color:#19313b;font:16px/1.6 system-ui,sans-serif}}
main{{max-width:1250px;margin:auto;padding:40px 24px}}header{{border-left:6px solid #138576;padding-left:22px;margin-bottom:28px}}
h1{{font-size:34px;margin:0}}h2{{margin-top:30px}}p{{color:#4b626d}}.cards{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}}
.card,section,details{{background:white;border:1px solid #dce5e8;border-radius:12px;padding:18px}}.card span{{display:block;color:#526873}}
.card strong{{font-size:27px}}section{{margin-top:22px;overflow-x:auto}}.tag{{display:inline-block;padding:3px 10px;border-radius:6px;font-weight:700}}
.PASS{{background:#d8f3e6;color:#096441}}.FAIL{{background:#ffe0df;color:#a62125}}.ERROR,.INCOMPLETE,.ATTENTION{{background:#fff0c7;color:#785200}}
table{{border-collapse:collapse;width:100%;min-width:780px}}th,td{{text-align:left;padding:13px 10px;border-bottom:1px solid #e1e8eb;vertical-align:top}}
.track{{height:5px;background:#e8edef;min-width:80px;margin-top:7px}}.bar{{height:5px;background:#138576}}.bar.FAIL{{background:#c63439}}.bar.ERROR{{background:#b88214}}
details{{margin-top:12px}}summary{{cursor:pointer;font-weight:650}}img{{width:100%;height:auto;border:1px solid #dce5e8}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f2f6f7;padding:14px}}
dl{{
    display:grid;
    grid-template-columns:minmax(0,240px) minmax(0,1fr);
    gap:12px 24px;
}}
dt{{
    min-width:0;
    font-weight:650;
    overflow-wrap:anywhere;
}}
dd{{
    min-width:0;
    margin:0;
    overflow-wrap:anywhere;
}}
@media(max-width:800px){{.cards{{grid-template-columns:repeat(2,1fr)}}h1{{font-size:28px}}dl{{display:block}}dd{{margin-bottom:12px}}}}
</style><main><header><p>AI GATEWAY / AUTOMATED TESTING</p><h1>Selenium test report</h1>
<p><span class="tag {status}">{status}</span> CSV-driven functional checks · Chrome</p></header>
<div class="cards">{cards}</div><section><h2>Results and timing</h2>
<p>Bar lengths compare individual case durations. Suite time also includes browser startup, screenshots and cleanup; it is not the GitHub job duration.</p>
<table><thead><tr><th>Case</th><th>Description</th><th>Status</th><th>Expected total</th><th>Actual total (RM)</th><th>Time</th></tr></thead>
<tbody>{''.join(body)}</tbody></table></section><section><h2>Failures and execution issues</h2>
{'<ul>' + ''.join(findings) + '</ul>' if findings else '<p>No failed cases or execution errors were recorded.</p>'}
</section><section><h2>Run information</h2><dl>{metadata_html}</dl></section>
<h2>Browser evidence</h2><p>Expand a case to review its observations and screenshot. Images are embedded in this HTML file.</p>
{''.join(details)}<p>Generated from results.json. This functional suite does not establish overall reliability or absence of security vulnerabilities.</p></main></html>'''
    destination = destination or source.parent / "report.html"
    destination.write_text(document, encoding="utf-8")
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Path to an existing results.json")
    args = parser.parse_args()
    print(generate(args.source))
