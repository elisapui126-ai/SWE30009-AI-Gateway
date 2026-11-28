# PHP implementation notes

The PHP setup and billing specification are in `README.md`.

## Request flow

1. Open `menu.php`; PHP renders the eight models from the server-owned catalogue.
2. Submit the usage form with POST to `cart.php`.
3. `cart.php` validates all usage and the batch option on the server.
4. Invalid input returns the form with escaped values and field errors, using HTTP 422.
5. Valid input is calculated on the server and displayed as a separate result page.
6. Edit usage posts the values back to menu.php. A new calculation opens a blank menu.php.

There is no JavaScript calculation, database, session state or API integration. PHP owns model prices. Submitted prices are never used.

## Model subtotals

The result page now includes a semantic four-column table: model/provider, applied rate, token count and model subtotal before SST. Batch subtotals already include the discount; the summary's savings explain the change from standard pricing and must not be deducted again. Standard rates are struck through above the applied rate when batch is enabled.

The original aggregate-rounding rule is unchanged: sum exact charges, apply the batch factor, round the subtotal to sen, calculate and round SST separately. Each displayed model subtotal is also rounded to sen for readability. If the sum of these displayed rows differs from the billed subtotal, a separate rounding-adjustment row reconciles the difference. This is a display reconciliation, not an additional fee.

Error summaries now link to the model inputs that need correction. Negative, fractional, oversized and malformed input remains rejected server-side. Blank usage is still a valid zero bill. Model subtotal cells expose a `line-subtotal` class for Selenium; compare the visible value against an independent expected value.

Run `"C:\xampp\php\php.exe" tools\check_billing.php` from the project root for development checks. This helper is not the required Selenium script and does not need to be treated as completed assessment evidence.

## Files to understand first

1. `app/menu.php`: form action, POST method, input names and model loop.
2. `app/cart.php`: validation branch, calculation call and output.
3. `app/includes/functions.php`: fixed catalogue, input checks, escaping and integer money calculations.

For comparison with the Week 7 sample: model usage replaces item quantity, the batch option replaces the discount option, and the model catalogue replaces the food menu. The automated testing language remains Python with Selenium.

## Verification evidence

The recorded local run and the Ubuntu/Windows CI artifacts each contain ten passing Selenium cases. The report documents the two manual reliability scenarios separately. See README.md for the specific CI run links, suite durations and limitations. A successful functional suite does not establish complete security or absence of defects.
