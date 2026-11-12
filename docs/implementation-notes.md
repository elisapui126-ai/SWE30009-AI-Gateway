# PHP implementation notes

This file replaces the previous JavaScript implementation notes. The full PHP setup and billing specification are in `README.md`.

## Request flow

1. Open `menu.php`; PHP renders the eight models from the server-owned catalogue.
2. Submit the usage form with POST to `cart.php`.
3. `cart.php` validates all usage and the batch option on the server.
4. Invalid input returns the form with escaped values and field errors, using HTTP 422.
5. Valid input is calculated on the server and displayed as a separate result page.
6. Edit usage posts the values back to menu.php. A new calculation opens a blank menu.php.

There is no JavaScript calculation, database, session state or API integration. PHP owns model prices. Submitted prices are never used.

## Version 4: model subtotals

The result page now includes a semantic four-column table: model/provider, applied rate, token count and model subtotal before SST. Batch subtotals already include the discount; the summary's savings explain the change from standard pricing and must not be deducted again. Standard rates are struck through above the applied rate when batch is enabled.

The original aggregate-rounding rule is unchanged: sum exact charges, apply the batch factor, round the subtotal to sen, calculate and round SST separately. Each displayed model subtotal is also rounded to sen for readability. If the sum of these displayed rows differs from the billed subtotal, a separate rounding-adjustment row reconciles the difference. This is a display reconciliation, not an additional fee.

Error summaries now link to the model inputs that need correction. Negative, fractional, oversized and malformed input remains rejected server-side. Blank usage is still a valid zero bill. Model subtotal cells expose a `line-subtotal` class for Selenium; compare the visible value against an independent expected value.

Run `"C:\xampp\php\php.exe" tools\check_billing.php` from the project root for development checks. This helper is not the required Selenium script and does not need to be treated as completed assessment evidence.

## Files to understand first

1. `app/menu.php`: form action, POST method, input names and model loop.
2. `app/cart.php`: validation branch, calculation call and output.
3. `app/includes/functions.php`: fixed catalogue, input checks, escaping and integer money calculations.

For comparison with the Week 7 sample: model usage replaces item quantity, the batch option replaces the discount option, and the model catalogue replaces the food menu. The automated testing language remains Python with Selenium.

## Environment verification

This package was checked for the eight-model catalogue, valid local include targets and absence of the old JavaScript dependency. Version 4 expected totals and rounding adjustments were independently checked using Python Decimal. A PHP executable is not available in the authoring environment, so actual PHP execution and rendered layout must be verified locally with XAMPP or another PHP runtime. No Selenium results are supplied at this stage.
