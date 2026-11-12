<?php
declare(strict_types=1);
require_once __DIR__ . '/includes/functions.php';
if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: menu.php', true, 303);
    exit;
}
$validation = validate_usage($_POST);
$errors = $validation['errors'];
if ($errors) {
    http_response_code(422);
    // Reuse the form to show errors while retaining safe, escaped input values.
    require __DIR__ . '/menu.php';
    exit;
}
$quantities = $validation['quantities'];
$batch = $validation['batch'];
$bill = calculate_bill($quantities, $batch);
$usedCount = count(array_filter($quantities, function ($value) { return $value > 0; }));
$pageTitle = 'Usage Summary';
$heading = 'Your usage, calculated.';
$subtitle = 'Review your model usage, batch savings and total amount to pay.';
require __DIR__ . '/includes/header.php';
?>
    <div class="calculator-layout" id="bill-result">
      <section class="panel model-panel" aria-labelledby="breakdown-heading">
        <div class="panel-heading"><div><h2 id="breakdown-heading">Usage breakdown</h2><p><?= $batch ? 'Batch pricing · 50% off model rates' : 'Standard pricing' ?></p></div><span class="currency"><?= $batch ? 'BATCH' : 'STANDARD' ?></span></div>
        <div class="table-scroll" role="region" aria-label="Model usage and subtotals; scroll horizontally on narrow screens" tabindex="0">
          <table class="breakdown-table" id="model-breakdown">
            <caption class="sr-only">Model usage, applied rates and model subtotals before SST</caption>
            <thead><tr><th scope="col">Model / provider</th><th scope="col">Applied rate<span class="table-unit">RM / 1,000 tokens</span></th><th scope="col">Tokens used</th><th scope="col">Model subtotal<span class="table-unit">Before SST</span></th></tr></thead>
            <tbody>
            <?php foreach (MODELS as $id => $model): ?>
              <?php if ($quantities[$id] === 0) { continue; } ?>
              <tr class="used-model-row" data-model-id="<?= e($id) ?>">
                <th scope="row"><div class="model-info"><span class="provider-icon provider-<?= e(strtolower($model['provider'])) ?>" aria-hidden="true"><?= e($model['provider'][0]) ?></span><div><span class="model-name"><?= e($model['name']) ?></span><span class="provider-name"><?= e($model['provider']) ?></span></div></div></th>
                <td class="line-rate"><?php if ($batch): ?><s class="original-rate"><span class="sr-only">Standard rate: </span><?= money($model['price_cents']) ?></s><?php endif; ?><span class="applied-rate"><?= money($batch ? intdiv($model['price_cents'], 2) : $model['price_cents']) ?></span></td>
                <td class="line-tokens"><?= number_format($quantities[$id]) ?></td>
                <td class="line-subtotal" data-subtotal-cents="<?= $bill['lines'][$id]['subtotal'] ?>"><?= money($bill['lines'][$id]['subtotal']) ?></td>
              </tr>
            <?php endforeach; ?>
            <?php if ($usedCount === 0): ?><tr><td class="empty-message" colspan="4">No model usage entered. Your total is RM 0.00.</td></tr><?php endif; ?>
            </tbody>
            <tfoot>
              <?php if ($bill['rounding_adjustment'] !== 0): ?>
                <tr class="rounding-row"><th scope="row" colspan="3">Displayed model subtotals</th><td><?= money($bill['displayed_line_sum']) ?></td></tr>
                <tr class="rounding-row"><th scope="row" colspan="3">Rounding adjustment</th><td id="rounding-adjustment"><?= $bill['rounding_adjustment'] < 0 ? '− ' : '+ ' ?><?= money(abs($bill['rounding_adjustment'])) ?></td></tr>
              <?php endif; ?>
              <tr class="table-total"><th scope="row" colspan="3">Subtotal before SST</th><td id="breakdown-subtotal"><?= money($bill['taxable']) ?></td></tr>
            </tfoot>
          </table>
        </div>
        <div class="input-help breakdown-help"><?= $batch ? 'Model subtotals include the 50% batch discount.' : 'Model subtotals use standard pricing.' ?> Only models with usage greater than zero are listed.</div>
        <div class="input-help breakdown-rounding">Line amounts are displayed to 2 decimal places. Billing sums unrounded charges before rounding; a rounding adjustment appears only when needed.</div>
      </section>
      <aside class="bill-column">
        <section class="panel bill-panel" aria-labelledby="bill-heading">
          <div class="panel-heading"><h2 id="bill-heading">Usage summary</h2><span class="currency">MYR</span></div>
          <div class="result-meta"><span id="used-models-count"><?= $usedCount ?> <?= $usedCount === 1 ? 'model' : 'models' ?> used</span><span id="total-tokens"><?= number_format(array_sum($quantities)) ?> tokens</span></div>
          <dl class="bill-breakdown">
            <div><dt>Usage subtotal</dt><dd id="subtotal"><?= money($bill['standard']) ?></dd></div>
            <div class="discount-row"><dt><?= $batch ? 'Batch savings (50%)' : 'Batch savings (off)' ?></dt><dd id="discount"><?= $bill['savings'] > 0 ? '− ' : '' ?><?= money($bill['savings']) ?></dd></div>
            <div><dt>Subtotal after discount</dt><dd id="taxable-subtotal"><?= money($bill['taxable']) ?></dd></div>
            <div><dt>SST (6%)</dt><dd id="sst"><?= money($bill['sst']) ?></dd></div>
          </dl>
          <div class="grand-total"><span>Total amount to pay</span><strong id="total-amount" name="total_amount" data-total-cents="<?= $bill['total'] ?>"><?= money($bill['total']) ?></strong></div>
          <p class="rounding-note">Model subtotals already include any batch discount. The summary shows how the savings were calculated; they are not deducted twice. SST is rounded separately.</p>
          <form action="menu.php" method="post">
            <?php foreach ($quantities as $id => $value): ?><input type="hidden" name="usage[<?= e($id) ?>]" value="<?= $value ?>"><?php endforeach; ?>
            <?php if ($batch): ?><input type="hidden" name="batch_api" value="1"><?php endif; ?>
            <button class="calculate-button" type="submit" id="edit-usage">Edit usage <span aria-hidden="true">←</span></button>
          </form>
          <a class="reset-button reset-link" id="new-calculation" href="menu.php">Start a new calculation</a>
        </section>
        <p class="billing-note">Demonstration estimate in MYR. No payment has been taken.</p>
      </aside>
    </div>
<?php require __DIR__ . '/includes/footer.php'; ?>
