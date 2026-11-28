# Functional test design — 10 CSV cases

The CSV defines ten functional cases and independently checked expected results. Recorded local, Ubuntu and Windows executions passed all ten cases; execution-specific results and evidence are preserved separately in the reports and CI artifacts linked from README.md. PHP development checks are separate from the formal browser suite.

## CSV location and meaning

Save the file at `tests/test_cases.csv` in the existing Git project. It is UTF-8, comma-separated, with one header row and exactly ten data rows. Monetary expected values are in MYR with two decimal places, without an RM prefix or thousands separator. Do not enter Excel formulas in the CSV.

| Input column | Model | Demo RM per 1,000 tokens |
| --- | --- | ---: |
| gpt_4_1_tokens | GPT-4.1 | 2.00 |
| gpt_4_1_mini_tokens | GPT-4.1 mini | 1.00 |
| gpt_4_1_nano_tokens | GPT-4.1 nano | 0.50 |
| gpt_6_1_sol_tokens | GPT-6.1 Sol | 4.00 |
| claude_sonnet_4_5_tokens | Claude Sonnet 4.5 | 3.00 |
| claude_haiku_4_5_tokens | Claude Haiku 4.5 | 1.50 |
| gemini_2_5_flash_tokens | Gemini 2.5 Flash | 1.00 |
| gemini_2_5_pro_tokens | Gemini 2.5 Pro | 2.50 |

`batch_api`: `0` means standard pricing; `1` means batch pricing.

| Expected column | Meaning |
| --- | --- |
| expected_subtotal | Displayed standard-price usage subtotal, before discount and SST |
| expected_discount | Displayed batch savings (positive amount; the UI shows subtraction) |
| expected_taxable_subtotal | Displayed subtotal after discount, before SST |
| expected_sst | Separately rounded 6% SST |
| expected_total | Final amount to pay |
| expected_rounding_adjustment | Signed adjustment reconciling displayed model subtotals; zero means no adjustment row |

## Case selection

| ID | Purpose | Batch | Expected total (RM) |
| --- | --- | --- | ---: |
| TC01 | All eight usage fields are zero; verify zero bill and no used-model rows | Off | 0.00 |
| TC02 | GPT-4.1 at 3,000 tokens; verify single-model standard billing | Off | 6.36 |
| TC03 | GPT-4.1 nano at 1,000 tokens; verify a lower-priced model | Off | 0.53 |
| TC04 | GPT-4.1 1,500; mini 2,000; Haiku 1,000; verify mixed-model summation | Off | 6.89 |
| TC05 | Models in catalogue order use 1,000 through 8,000 tokens; exercise all eight input mappings with distinct values | Off | 76.85 |
| TC06 | Same input as TC02 with batch enabled | On | 3.18 |
| TC07 | Same input as TC04 with batch enabled; also exercises SST rounding | On | 3.45 |
| TC08 | Same input as TC05 with batch enabled | On | 38.43 |
| TC09 | Mini and Gemini Flash each use 1,005 tokens; verify aggregate rounding and displayed-line reconciliation | Off | 2.13 |
| TC10 | Each of the eight models uses the inclusive maximum of 1,000,000 tokens; also exercises thousands separators | Off | 16,430.00 |

TC02/TC06, TC04/TC07 and TC05/TC08 keep usage unchanged while switching batch, making discount behavior easier to compare. TC05 and TC08 use distinct per-model quantities to help expose incorrect input mappings; a single aggregate result still does not prove each model is independently correct.

## Independent expected-value method

The expected values were transcribed and checked using Python Decimal and the written rate/rounding specification, without calling the PHP calculation function. Expected amounts remain fixed values in the CSV. The Selenium runner should read them rather than ask the application for its own expected answer.

Sum exact model charges, apply the batch factor, round the taxable subtotal half-up to sen, then separately calculate and round 6% SST. Add the rounded subtotal and rounded SST.

### TC07: SST rounding

Standard subtotal = RM3.00 + RM2.00 + RM1.50 = RM6.50. Batch subtotal = RM3.25. SST = RM0.195, rounded half-up to RM0.20. Total = RM3.45.

### TC09: line reconciliation

Each of the two charges is `1005 / 1000 * RM1.00 = RM1.005`. Displayed line subtotals are RM1.01 each, summing to RM2.02. The exact aggregate charge is RM2.010, which rounds to RM2.01. Therefore the display adjustment is **-RM0.01**. SST rounds to RM0.12, giving total RM2.13.

This confirms the agreed aggregate-rounding rule rather than summing individually rounded line amounts for billing.

## Browser execution

For each CSV row, the Selenium script opens menu.php afresh, enter all eight inputs, set batch, submit, and compare the visible subtotal, savings, taxable subtotal, SST and total against this row. It should also verify used-model names/token counts, reconciliation and no extra model rows, while collecting the required console and webpage evidence. The runner continues after individual failures and finishes with a failing exit status if any case fails.

These ten valid-input functional cases do not replace the two required manual reliability scenarios. XSS and excessive numeric usage were tested manually and documented in the project report.
