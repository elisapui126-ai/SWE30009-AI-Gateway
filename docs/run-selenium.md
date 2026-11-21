# Run the CSV-driven Selenium suite

## Requirements

Use the PHP version with the model-subtotal table (version 4) and the matching ten-case `tests/test_cases.csv`. The script does not modify web-application source files. It uses standard Python libraries plus Selenium 4.52.0.

## Two terminals on Windows

Terminal 1: open the existing Git project root and start PHP:

```bat
"C:\xampp\php\php.exe" -S 127.0.0.1:8000 -t app
```

Keep it running. Confirm `http://127.0.0.1:8000/menu.php` opens normally.

Terminal 2: open the same project root, activate the existing environment and run:

```bat
.venv\Scripts\activate
python -m pip install -r requirements.txt
python tests\run_selenium.py
```

Do not interact with the browser window while the suite runs. The suite closes the browser when finished. The driver is automatically resolved by Selenium Manager, as in the previous environment smoke check. `CHROME_BINARY` may optionally select a Chrome executable if a different installation is required.

### Console presentation and sidebar update (version 5)

Live console results use a green `✅ PASS`, red `❌ FAIL` or yellow `⚠ ERROR` prefix. The final summary is coloured according to the real result; formatting does not change assertions or exit codes. UTF-8 output is configured by the script. ANSI colours are enabled only when the terminal supports them; otherwise the status text and symbol remain. A non-Unicode output encoding falls back to `[PASS]`, `[FAIL]` or `[ERROR]`. `NO_COLOR` disables ANSI colours.

`console.log` remains undecorated text, and structured result statuses remain plain PASS/FAIL/ERROR. Screenshot filenames are unchanged.

The website sidebar now uses a full-height page grid with sticky navigation content on desktop. Its background stretches to the document bottom, including in long full-page screenshots. Narrow screens use a compact top navigation area. This is a real webpage layout change, not an alteration of saved evidence images. The menu navigation item is now a working link.

After replacing `app/styles.css`, `app/includes/header.php` and `tests/run_selenium.py`, reload menu.php (Ctrl+F5) and run the tests again to produce matching console and webpage evidence. The PHP server does not need to restart for these file edits. Review TC10's full-page image to verify the sidebar background reaches the page bottom. Keep earlier runs separate.

For a different server location, provide the full menu URL:

```bat
python tests\run_selenium.py --url http://localhost/swe30009-ai-gateway/menu.php
```

To run without a visible browser:

```bat
python tests\run_selenium.py --headless
```

The `CI=true` environment variable also enables headless mode. Future Ubuntu and Windows workflows can use the same script and CSV.

## What is checked

- All ten cases are read from CSV, rather than embedded as test inputs in Python.
- A new menu page is loaded for every case.
- The eight input fields and the requested batch state are checked.
- Visible standard subtotal, discount, taxable subtotal, SST, final total and rounding adjustment are compared with CSV expectations using Decimal.
- Used-model IDs, names and individual token counts are checked; zero-usage models must not appear as used rows.
- Displayed model subtotals plus any adjustment must reconcile to the expected taxable subtotal. This is a consistency check; it does not independently verify every per-model price/subtotal.
- The result-table subtotal must also agree with the expected taxable subtotal.

The script reads the values displayed to users, not the app's internal `data-total-cents` attribute or PHP functions. Model identifiers and expected names are metadata in the script; case input quantities and expected monetary values come from CSV.

## Results and evidence

Each run creates a new directory under `reports/run_<UTC timestamp>/`:

- `console.log`: text printed during that run.
- `results.csv`: case outcomes, expected/actual totals, times, reasons and screenshot paths.
- `results.json`: structured results and environment information for later automated reporting.
- `screenshots/TC01_PASS.png` etc.: actual browser screenshots captured after each case, including failures when the browser remains available.

Full-page Chrome screenshots are attempted first. If Chrome's full-page API is unavailable, the script saves a normal viewport screenshot and clearly records `viewport fallback`. Review these fallback images and capture additional page evidence if the final total is outside the viewport.

Status meanings:

- PASS: the assertions succeeded and screenshot evidence was saved.
- FAIL: a result assertion failed; the reason identifies the difference.
- ERROR: a technical problem, timeout, or screenshot failure prevented a completed case.
- SETUP ERROR: CSV loading or initial browser setup failed; cases not executed must not be reported as passes.

The script continues after individual failures and attempts to restart a broken browser after an ERROR. Exit code 0 means all ten cases passed; 1 means at least one case failed/errored; 2 means suite setup failed. This lets GitHub Actions correctly detect unsuccessful runs later.

## Console screenshots for the assessment report

The log file is not a screenshot. The project also requires screenshot evidence of console PASS/FAIL output. After a real run, take Windows screenshots of the terminal showing all ten case IDs and their statuses (two or more screenshots are fine). Preserve the real browser screenshots from that same run. Do not combine evidence from different runs without labelling it.

The timestamped reports folder is normally ignored by Git. Keep it on your PC for report preparation; later workflows will upload generated evidence as artifacts. The Python script and full CSV content must still be included in the report appendix.

## Verification status of this delivery

Syntax, CSV loading and pure value-parsing helpers can be checked in the authoring environment. Selenium and PHP are not installed there, so no actual Selenium browser run or ten-case pass result is claimed. Run on the student's prepared Windows environment to produce the first real results.

Official references: [Explicit waits](https://www.selenium.dev/documentation/webdriver/waits/), [Selenium Manager](https://www.selenium.dev/documentation/selenium_manager/).
