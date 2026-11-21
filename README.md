# SWE30009 AI Gateway — PHP version

[![Ubuntu tests](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-ubuntu.yml/badge.svg)](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-ubuntu.yml)
[![Windows tests](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-windows.yml/badge.svg)](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-windows.yml)

This version follows the Week 7 tutorial structure: `menu.php` submits a POST form to `cart.php`. PHP validates usage and calculates the bill on the server. JavaScript is not required.

## Current scope

Implemented: eight-model calculator, batch discount, SST, server validation, result page and edit/new-calculation actions. The ten-case CSV and Python Selenium script are supplied. Run them locally to produce real browser-test evidence. Manual reliability evidence, GitHub Actions workflows, automated HTML reporting and the final assessment report remain to be completed.

## XAMPP on Windows

1. Copy the **contents** of `app` to `C:\xampp\htdocs\swe30009-ai-gateway` (adjust the XAMPP drive if needed).
2. Start **Apache** in XAMPP Control Panel. MySQL is not needed.
3. Open `http://localhost/swe30009-ai-gateway/menu.php`.

Your Git repository remains in your existing `D:\...\Assignments\Project` directory. The htdocs folder is only a runtime copy; edit the tracked `app` files and copy them to htdocs after changes.

## Alternative: PHP built-in server

If the PHP executable is at `C:\xampp\php\php.exe`, run this from your Git project root:

```bat
"C:\xampp\php\php.exe" -S 127.0.0.1:8000 -t app
```

Open `http://127.0.0.1:8000/menu.php`. This serves the tracked files directly, so no htdocs copying is required. Do not start Apache just for this alternative. The Python HTTP server cannot execute these PHP files.

Use 64-bit PHP 7.4 or later. No PHP packages, database or API key are required. The existing Python virtual environment remains for the later Selenium test script.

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

## Files

- `app/menu.php`: catalogue and form; retains values after errors or Edit.
- `app/cart.php`: POST handler, validation and result page.
- `app/includes/functions.php`: server-owned prices, validation, money formatting and calculation.
- `app/includes/header.php`, `footer.php`: shared page layout.
- `app/index.php`: redirects the folder root to menu.php.
- `app/styles.css`: presentation only.
- `tools/check_billing.php`: local development checks for totals, line reconciliation and validation (not the required Selenium suite).

No hidden prices are submitted or trusted. The hidden usage fields on the Edit form only refill the next form; cart.php always validates them again.

## Manual walkthrough

1. GPT-4.1 = 3000, others blank, batch off: subtotal RM6.00, SST RM0.36, total RM6.36.
2. Edit usage, enable batch and calculate: taxable subtotal RM3.00, SST RM0.18, total RM3.18.
3. Negative usage: show field error and no bill (HTTP 422).
4. Reset and calculate with blanks: total RM0.00.
5. Edit preserves usage and batch; Start a new calculation clears both.

These steps are development guidance, not completed assessment evidence.

## Version 4 result-page improvements

The result table includes per-model subtotals before SST, with batch discount already applied when selected. It also shows the original and discounted rates. Billing still sums unrounded charges before rounding, as specified above. When displayed two-decimal line subtotals do not add up to that billed subtotal, a rounding-adjustment row reconciles the displayed amount. It is not an extra fee. Error summaries link directly to invalid model fields.

Run the development checks from your project root:

```bat
"C:\xampp\php\php.exe" tools\check_billing.php
```

Use another terminal if the PHP server is already running. A failure exits with an error; successful checks print PASS. The checks cover ordinary and batch bills, mixed models, zero usage, both signs of rounding adjustment and input validation. They do not replace CSV-driven Selenium execution or manual reliability testing.

## Selenium suite

Keep the PHP server running. In another terminal at the project root:

```bat
.venv\Scripts\activate
python -m pip install -r requirements.txt
python tests\run_selenium.py
```

See `docs/run-selenium.md` for expected behavior, output files, screenshots, status meanings and alternate URLs. Each run writes a new `reports/run_<UTC timestamp>` directory. The generated logs are not a substitute for the required console screenshots; take real terminal screenshots after the run.

### Test design

Navigate to `menu.php` before each CSV case, enter the eight usage values, set `#batch-api`, click `#calculate-usage`, wait for the result and compare visible `#total-amount` against an independently computed CSV value. Keep the existing input IDs `usage-<model-id>`. Use a configurable base URL for local XAMPP, the built-in server and CI. Do not use Python's HTTP server to run PHP.
