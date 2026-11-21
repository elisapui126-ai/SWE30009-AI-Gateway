<!-- Copy the two lines below into your root README.md, under its title. -->
[![Ubuntu tests](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-ubuntu.yml/badge.svg)](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-ubuntu.yml)
[![Windows tests](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-windows.yml/badge.svg)](https://github.com/elisapui126-ai/SWE30009-AI-Gateway/actions/workflows/test-windows.yml)

<!-- Optional short README section -->
## Automated testing

Run either manual workflow from the Actions tab. Each starts the PHP application, executes the 10 CSV-driven Selenium cases and uploads an HTML report, screenshots, JSON/CSV results and logs as an artifact. Both jobs have a 30-minute timeout. See [CI guide](docs/github-actions.md) for evidence collection and cross-platform comparison. Actual outcomes are shown by the workflow badges and generated reports.
