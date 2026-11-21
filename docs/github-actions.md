# Run the extension workflows

These additions use the existing app, CSV and Selenium runner without changing their billing rules or assertions.

## Before the first run

Ensure the default branch contains app/, tests/run_selenium.py, tests/test_cases.csv, requirements.txt, tools/generate_report.py, tools/run_ci.py and both .github/workflows files. GitHub workflow files must be on the default branch for the manual trigger to appear. Add the two Markdown badge lines from docs/readme-ci-badges.md to your existing README.md.

## GitHub Actions

1. Open the repository and select Actions.
2. Select AI Gateway — Ubuntu, then Run workflow. Select the default branch and run it.
3. Open the run and inspect the test step. A successful run should execute 10/10 with PASS 10, FAIL 0, ERROR 0.
4. Under Artifacts, download ai-gateway-ubuntu-<run id>-<attempt>. Extract it and open run/report.html.
5. Repeat for AI Gateway — Windows on the SAME commit. Compare the commit and csv_sha256 fields in both reports. Also check browser versions: stable can advance between runs.
6. Record real suite times and outcomes. Do not infer that Windows or Ubuntu is faster from one short run; provisioning and screenshot capture affect timing.

Both workflows are manual, use the required latest OS runner labels and have a 30-minute job timeout. Each installs Python, PHP, Chrome and its matching ChromeDriver, installs requirements, starts the PHP server, polls readiness, runs Selenium headlessly and generates a self-contained HTML report. PHP is stopped even after test failure. Paths use pathlib and subprocess argument lists to support both OSs. No XAMPP installation is needed on hosted runners.

## Evidence to keep for the assessment

- Workflow files with OS-specific comments and README badges.
- Screenshots showing successful runs on both OSs and their commit.
- Workflow run history screenshots, the console output and the HTML report screenshot.
- The direct artifact link from the successful run, plus the workflow run URL.
- Downloaded evidence ZIPs, since hosted artifacts expire (requested retention: 90 days, subject to repository policy).
- A comparison table using actual results: OS, commit, browser version, executed, pass/fail/error, suite time, observations.

A private repository's artifacts require authorized access. Keep the lecturer's required repository access in mind when submitting links.

## Local report generation from an existing run

This does not rerun the tests or alter their results:

```bat
python tools\generate_report.py "reports\run_YOUR_TIMESTAMP\results.json"
```

Open report.html in that run's directory. The direct command python tests\run_selenium.py remains unchanged; CI calls the wrapper to generate HTML automatically.

## Failure behavior

Test assertions still return a nonzero exit code. A browser startup or server error is reported as incomplete, never as a successful zero-test suite. The upload step runs after earlier failures so any available diagnostics are retained. If dependency or browser installation fails before the test step, no HTML report may exist; inspect that earlier failed step. A hard job timeout or cancellation can prevent report generation and upload.

Suite time includes browser startup, browser checks, screenshots and cleanup. Orchestration time additionally includes PHP startup and readiness. Neither is the complete GitHub job duration, which includes environment setup and artifact upload.

## Official references

- https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow
- https://github.com/actions/checkout
- https://github.com/actions/setup-python
- https://github.com/shivammathur/setup-php
- https://github.com/browser-actions/setup-chrome
- https://github.com/actions/upload-artifact
