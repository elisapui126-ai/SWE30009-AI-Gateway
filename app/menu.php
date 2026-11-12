<?php
declare(strict_types=1);
require_once __DIR__ . '/includes/functions.php';

// cart.php supplies $validation on a validation failure. The Edit button also
// posts usage here so the user can revise the submitted values.
$validation = $validation ?? validate_usage($_POST);
$errors = $errors ?? [];
$values = $validation['values'];
$batch = $validation['batch'];
$pageTitle = 'Usage Calculator';
$heading = 'Model usage, made clear.';
$subtitle = 'Enter your token usage and calculate an estimated bill across eight AI models.';
require __DIR__ . '/includes/header.php';
?>
    <?php if ($errors): ?>
      <div id="form-error" class="form-error" role="alert">
        <strong><?= e($errors['form'] ?? 'Check the highlighted usage fields. No bill was generated.') ?></strong>
        <ul class="error-list">
        <?php foreach (MODELS as $id => $model): ?>
          <?php if (isset($errors[$id])): ?><li><a href="#usage-<?= e($id) ?>"><?= e($model['name']) ?>: <?= e($errors[$id]) ?></a></li><?php endif; ?>
        <?php endforeach; ?>
        </ul>
      </div>
    <?php endif; ?>
    <form id="usage-form" action="cart.php" method="post" novalidate>
      <div class="calculator-layout">
        <section class="panel model-panel" aria-labelledby="models-heading">
          <div class="panel-heading"><div><h2 id="models-heading">Model catalogue</h2><p>8 models · 3 providers</p></div><span class="unit-label">RM / 1,000 tokens</span></div>
          <div class="column-labels" aria-hidden="true"><span>MODEL / PROVIDER</span><span>RATE</span><span>TOKENS USED</span></div>
          <div id="model-list">
          <?php foreach (MODELS as $id => $model): ?>
            <div class="model-row">
              <div class="model-info">
                <span class="provider-icon provider-<?= e(strtolower($model['provider'])) ?>" aria-hidden="true"><?= e($model['provider'][0]) ?></span>
                <div><label class="model-name" for="usage-<?= e($id) ?>"><?= e($model['name']) ?></label><span class="provider-name"><?= e($model['provider']) ?></span></div>
              </div>
              <span class="model-rate"><?= money($model['price_cents']) ?></span>
              <div>
                <input class="token-input" type="text" inputmode="numeric" id="usage-<?= e($id) ?>" name="usage[<?= e($id) ?>]" value="<?= e($values[$id] ?? '') ?>" placeholder="0" autocomplete="off" spellcheck="false" aria-describedby="usage-help error-<?= e($id) ?>" <?= isset($errors[$id]) ? 'aria-invalid="true"' : '' ?>>
                <span id="error-<?= e($id) ?>" class="field-error" <?= isset($errors[$id]) ? '' : 'hidden' ?>><?= e($errors[$id] ?? '') ?></span>
              </div>
            </div>
          <?php endforeach; ?>
          </div>
          <div class="input-help" id="usage-help">Whole tokens only, from 0 to 1,000,000 per model. Blank fields count as zero. This is a demonstration limit.</div>
        </section>
        <aside class="bill-column">
          <section class="panel batch-panel">
            <div class="batch-title"><span class="batch-icon" aria-hidden="true">↗</span><h2>Batch API</h2><span class="saving-badge">SAVE 50%</span></div>
            <p>Apply a 50% discount to all model usage in this calculation.</p>
            <label class="switch-label" for="batch-api"><span>Use batch pricing</span><span class="switch"><input type="checkbox" id="batch-api" name="batch_api" value="1" <?= $batch ? 'checked' : '' ?>><span class="switch-track"></span></span></label>
          </section>
          <section class="panel bill-panel">
            <div class="panel-heading"><h2>Calculate your bill</h2><span class="currency">MYR</span></div>
            <p class="summary-status">Enter model usage, select your pricing option and calculate to view the full breakdown.</p>
            <button class="calculate-button" type="submit" id="calculate-usage" name="calculate">Calculate Usage <span aria-hidden="true">→</span></button>
            <a class="reset-button reset-link" id="reset-usage" href="menu.php">Reset usage</a>
          </section>
          <p class="billing-note">Your estimate includes 6% SST. Batch pricing applies to all entered usage.</p>
        </aside>
      </div>
    </form>
<?php require __DIR__ . '/includes/footer.php'; ?>
