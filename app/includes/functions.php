<?php
declare(strict_types=1);

// Fictional gateway tariffs, in Malaysian sen per 1,000 combined tokens.
// No prices or model names are trusted from the submitted form.
const MODELS = [
    'gpt-4-1' => ['name' => 'GPT-4.1', 'provider' => 'OpenAI', 'price_cents' => 200],
    'gpt-4-1-mini' => ['name' => 'GPT-4.1 mini', 'provider' => 'OpenAI', 'price_cents' => 100],
    'gpt-4-1-nano' => ['name' => 'GPT-4.1 nano', 'provider' => 'OpenAI', 'price_cents' => 50],
    'gpt-6-1-sol' => ['name' => 'GPT-6.1 Sol', 'provider' => 'OpenAI', 'price_cents' => 400],
    'claude-sonnet-4-5' => ['name' => 'Claude Sonnet 4.5', 'provider' => 'Anthropic', 'price_cents' => 300],
    'claude-haiku-4-5' => ['name' => 'Claude Haiku 4.5', 'provider' => 'Anthropic', 'price_cents' => 150],
    'gemini-2-5-flash' => ['name' => 'Gemini 2.5 Flash', 'provider' => 'Google', 'price_cents' => 100],
    'gemini-2-5-pro' => ['name' => 'Gemini 2.5 Pro', 'provider' => 'Google', 'price_cents' => 250],
];
const MAX_TOKENS = 1000000;

function e(string $text): string
{
    return htmlspecialchars($text, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function money(int $cents): string
{
    return 'RM ' . number_format($cents / 100, 2, '.', ',');
}

function round_ratio(int $numerator, int $denominator): int
{
    // All amounts are non-negative. Integer arithmetic gives half-up rounding.
    return intdiv($numerator + intdiv($denominator, 2), $denominator);
}

function validate_usage(array $post): array
{
    $errors = [];
    $values = [];
    $quantities = [];
    $usage = $post['usage'] ?? null;
    if (!is_array($usage)) {
        $errors['form'] = 'No valid usage form was supplied. Please enter your usage below.';
        $usage = [];
    }
    foreach (MODELS as $id => $model) {
        $raw = $usage[$id] ?? '';
        if (!is_string($raw)) {
            $errors[$id] = 'Enter one whole-number usage value.';
            $values[$id] = '';
            continue;
        }
        $raw = trim($raw);
        $values[$id] = $raw;
        if ($raw === '') {
            $quantities[$id] = 0;
            continue;
        }
        if (!preg_match('/\A[0-9]+\z/', $raw)) {
            $errors[$id] = 'Enter a whole number from 0 to 1,000,000.';
            continue;
        }
        // Check the string length before casting, including huge submitted values.
        $normalised = ltrim($raw, '0');
        if (strlen($normalised) > 7 || (int) $normalised > MAX_TOKENS) {
            $errors[$id] = 'Maximum: 1,000,000 tokens.';
            continue;
        }
        $quantities[$id] = (int) $normalised;
    }
    foreach (array_keys($usage) as $id) {
        if (!array_key_exists($id, MODELS)) {
            $errors['form'] = 'The form contains an unknown model. Please use the model catalogue below.';
        }
    }
    $batchValue = $post['batch_api'] ?? '0';
    if ($batchValue !== '0' && $batchValue !== '1') {
        $errors['form'] = 'Invalid batch option. Please choose the option again.';
    }
    return [
        'errors' => $errors,
        'values' => $values,
        'quantities' => $quantities,
        'batch' => $batchValue === '1',
    ];
}

function calculate_bill(array $quantities, bool $batch): array
{
    $numerator = 0;
    $lines = [];
    $displayedLineSum = 0;
    foreach (MODELS as $id => $model) {
        $lineNumerator = $quantities[$id] * $model['price_cents'];
        $numerator += $lineNumerator;
        $lineSubtotal = round_ratio($lineNumerator, $batch ? 2000 : 1000);
        $lines[$id] = [
            'subtotal' => $lineSubtotal,
        ];
        $displayedLineSum += $lineSubtotal;
    }
    $standard = round_ratio($numerator, 1000);
    // Apply the batch factor before rounding the taxable subtotal to sen.
    $taxable = round_ratio($numerator, $batch ? 2000 : 1000);
    $sst = round_ratio($taxable * 6, 100);
    return [
        'standard' => $standard,
        'savings' => $standard - $taxable,
        'taxable' => $taxable,
        'sst' => $sst,
        'total' => $taxable + $sst,
        'lines' => $lines,
        'displayed_line_sum' => $displayedLineSum,
        // Preserve aggregate rounding. Reconcile displayed, rounded line items.
        'rounding_adjustment' => $taxable - $displayedLineSum,
    ];
}
