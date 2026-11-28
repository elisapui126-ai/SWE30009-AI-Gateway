# SWE30009 AI Gateway

[![Ubuntu tests](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-ubuntu.yml/badge.svg)](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-ubuntu.yml)
[![Windows tests](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-windows.yml/badge.svg)](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-windows.yml)

A PHP application that calculates usage charges for eight AI models from three providers. Users enter token usage, optionally select 50% batch pricing, and view model subtotals, savings, 6% SST and the final bill. Rates are fictional MYR prices for this coursework; no live AI service is connected.

The form in `app/menu.php` submits to `app/cart.php` using POST. PHP validates usage and calculates the bill on the server. Invalid input returns field errors without generating a bill. Edit usage preserves the submitted values; Start a new calculation clears them.

## Run locally on Windows

Use PHP 8.2 (the version configured in CI), Python 3.12 and Google Chrome. No database or API key is required. Run commands from the repository root.

Terminal 1 — start PHP using XAMPP's PHP executable (adjust the installation path if needed):

```bat
"C:\xampp\php\php.exe" -S 127.0.0.1:8000 -t app
```

If PHP is already on PATH, use `php -S 127.0.0.1:8000 -t app` instead. Keep this terminal open and visit [the usage calculator](http://127.0.0.1:8000/menu.php). This command serves the tracked app directly; Apache is not needed for this method.

Terminal 2 — create the Python environment once, then install dependencies and run the Selenium suite:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python tests\run_selenium.py
```

If `.venv` already exists, skip its creation. For subsequent sessions, activate it before running tests. The suite opens Chrome and closes it when finished. Do not interact with the browser during execution.

For XAMPP Apache instead, copy the contents of `app` into `C:\xampp\htdocs\swe30009-ai-gateway`, start Apache, and use:

```bat
python tests\run_selenium.py --url http://localhost/swe30009-ai-gateway/menu.php
```

Keep the runtime copy synchronized with `app`. MySQL is not required. Python's HTTP server cannot execute PHP.

## Automated tests

`tests/test_cases.csv` contains exactly ten cases with independently prepared expected results. Coverage includes zero usage, single and mixed models, all eight models, standard/batch pricing, rounding reconciliation and maximum allowed usage.

The runner reads cases from CSV, opens a fresh form for each case, fills the inputs and submits the form. It checks six monetary results using `Decimal`, used-model identities and token counts, and consistency between displayed line subtotals and the billed subtotal. These checks do not independently verify every model's individual displayed rate/subtotal.

Each run creates `reports/run_<UTC timestamp>/` with a console log, JSON/CSV results and named browser screenshots. PASS, FAIL and ERROR are distinguished; individual case failures do not stop later cases. Exit codes are 0 for all passed, 1 for case failures/errors, and 2 for suite setup failure.

```bat
python tests\run_selenium.py --headless
python tools\generate_report.py "reports\run_YOUR_TIMESTAMP\results.json"
```

Open the resulting `report.html`. Screenshots are embedded in the HTML. Keep real terminal screenshots separately for the assessment report. See [the Selenium guide](docs/run-selenium.md) and [test-case design](docs/test-case-plan.md).

## GitHub Actions

Two manually triggered workflows run the same application and CSV-driven Selenium suite:

| Workflow | Runner | Job timeout |
| --- | --- | --- |
| [Ubuntu](.github/workflows/test-ubuntu.yml) | `ubuntu-latest` | 30 minutes |
| [Windows](.github/workflows/test-windows.yml) | `windows-latest` | 30 minutes |

Open **Actions**, select a workflow, then choose **Run workflow**. Each workflow checks out the code, sets up Python, PHP, Chrome and a matching ChromeDriver, installs `requirements.txt`, starts PHP, waits for server readiness, runs headless Selenium, generates the HTML report and cleans up the server.

Available evidence is uploaded using `if: always()`; test failures still produce a failing job status. Download and extract the artifact, then open `run/report.html`. It includes results, timings, failure details, environment metadata and embedded browser screenshots. Artifact retention is configured to 90 days, subject to repository policy.

Recorded successful executions at commit `bcc4c7f8db19bdc83f3ade92739c970ddd604210`:

| Environment | Results | Suite duration | Evidence |
| --- | --- | ---: | --- |
| Ubuntu | 10 passed; 0 failed; 0 errors | 13.589 s | [Run](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/runs/44866639659) · [Artifact](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/runs/44866639659/artifacts/14691912139) |
| Windows | 10 passed; 0 failed; 0 errors | 22.360 s | [Run](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/runs/44867034999) · [Artifact](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/runs/44867034999/artifacts/14691778277) |

These are recorded runs, not a claim about every later revision. Suite duration includes browser startup, case execution, screenshots and cleanup; it is different from total workflow duration. One run per platform does not establish a general performance ranking. Private-repository evidence requires authorized access, and artifact links are usable only while the artifacts remain available.

See [CI setup and evidence](docs/github-actions.md).

## Prices and rules

Fictional MYR gateway rates per 1,000 combined tokens:

| Model | Provider | RM |
| --- | --- | ---: |
| GPT-4.1 | OpenAI | 2.00 |
| GPT-4.1 mini | OpenAI | 1.00 |
| GPT-4.1 nano | OpenAI | 0.50 |
| GPT-6.1 Sol | OpenAI | 4.00 |
| Claude Sonnet 4.5 | Anthropic | 3.00 |
| Claude Haiku 4.5 | Anthropic | 1.50 |
| Gemini 2.5 Flash | Google | 1.00 |
| Gemini 2.5 Pro | Google | 2.50 |

Names include historical models and do not assert current availability. Prices are not official provider quotes. Input/output/cached/reasoning tokens are not charged separately in this simplified calculator.

Usage must be digit-only integers from 0 to 1,000,000 inclusive; surrounding whitespace is trimmed, blanks mean zero and leading zeroes are allowed. The upper bound is a demonstration rule. Negatives, fractions, exponent notation, separators, text, nested arrays and unknown models are rejected on submission. All output derived from submitted text is HTML-escaped.

Sum unrounded model charges, apply batch factor (1 or 0.5), then round the taxable subtotal half-up to two decimal places. Calculate 6% SST from that rounded subtotal and round SST separately. Add them for the total. Displayed savings equal the difference of the two displayed subtotals. All monetary calculations use integer sen and integer division.

The 6% SST and 50% batch discount implement the assignment specification, not real tax guidance or provider batch support.

## Manual reliability analysis

The project report records two manual scenarios: an XSS payload in a usage field, and an excessively large numeric value. Both were rejected without a bill. No XSS alert was observed for the tested payload. After replacing the excessive value with 3,000 GPT-4.1 tokens and leaving batch pricing off, normal calculation returned RM6.36.

Relevant safeguards are digit-only validation, range checks before integer conversion, escaped output and rejection before billing. These observations are limited to the tested inputs; they do not establish complete XSS protection or long-term reliability. Negative and fractional usage are also rejected. The manual scenarios are separate from the ten valid-input Selenium cases.

## Repository structure

| Path | Purpose |
| --- | --- |
| `app/` | PHP pages, shared validation/billing logic and CSS |
| `tests/run_selenium.py` | CSV-driven Selenium runner |
| `tests/test_cases.csv` | Ten cases and six expected monetary fields |
| `requirements.txt` | Pinned Selenium dependency |
| `tools/check_billing.php` | Additional PHP development checks |
| `tools/run_ci.py` | PHP lifecycle, Selenium execution and report orchestration |
| `tools/generate_report.py` | Self-contained HTML report generation |
| `.github/workflows/` | Ubuntu and Windows workflows |
| `docs/` | Execution guides, test design and implementation notes |

Generated `reports/`, Python environments, local PDF documents and ZIP archives are ignored by Git. The assessment PDF is submitted separately through Canvas.

Optional PHP development checks:

```bat
"C:\xampp\php\php.exe" tools\check_billing.php
```

These checks supplement the Selenium suite and manual reliability analysis.
