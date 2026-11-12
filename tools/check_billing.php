<?php
declare(strict_types=1);
require_once __DIR__ . '/../app/includes/functions.php';

// Development checks with independently specified expected values in sen.
// These do NOT replace the assignment's ten CSV-driven Selenium test cases.
function check(bool $condition, string $message): void
{
    if (!$condition) {
        throw new RuntimeException('FAIL: ' . $message);
    }
}

$fixtures = [
    ['Single model', ['gpt-4-1' => 3000], false, 600, 36, 636, 0],
    ['Single model batch', ['gpt-4-1' => 3000], true, 300, 18, 318, 0],
    ['Mixed models', ['gpt-4-1' => 1500, 'gpt-4-1-mini' => 2000, 'claude-haiku-4-5' => 1000], false, 650, 39, 689, 0],
    ['Mixed models batch', ['gpt-4-1' => 1500, 'gpt-4-1-mini' => 2000, 'claude-haiku-4-5' => 1000], true, 325, 20, 345, 0],
    ['Rounding adjustment minus', ['gpt-4-1-mini' => 5, 'gemini-2-5-flash' => 5], false, 1, 0, 1, -1],
    ['Rounding adjustment plus', ['gpt-4-1-mini' => 5, 'gemini-2-5-flash' => 5], true, 1, 0, 1, 1],
    ['Zero usage', [], false, 0, 0, 0, 0],
];

foreach ($fixtures as $fixture) {
    [$label, $input, $batch, $subtotal, $sst, $total, $adjustment] = $fixture;
    $quantities = array_fill_keys(array_keys(MODELS), 0);
    foreach ($input as $id => $value) { $quantities[$id] = $value; }
    $bill = calculate_bill($quantities, $batch);
    check($bill['taxable'] === $subtotal, $label . ' subtotal');
    check($bill['sst'] === $sst, $label . ' SST');
    check($bill['total'] === $total, $label . ' total');
    check($bill['rounding_adjustment'] === $adjustment, $label . ' adjustment');
    check(array_sum(array_column($bill['lines'], 'subtotal')) + $adjustment === $subtotal, $label . ' line reconciliation');
    echo 'PASS: ' . $label . PHP_EOL;
}

foreach (['-1', '1.5', 'abc', '1e3', '1,000', '1000001', ['1']] as $badValue) {
    $validation = validate_usage(['usage' => ['gpt-4-1' => $badValue]]);
    check(isset($validation['errors']['gpt-4-1']), 'invalid input is rejected');
}
check(count(validate_usage(['usage' => []])['errors']) === 0, 'blank usage is accepted');
check(count(validate_usage(['usage' => ['unknown-model' => '1']])['errors']) > 0, 'unknown model is rejected');
check(e('<script>') === '&lt;script&gt;', 'HTML escaping');
echo 'PASS: input validation and HTML escaping' . PHP_EOL;
echo 'Development checks completed. Selenium and visual testing remain separate.' . PHP_EOL;
