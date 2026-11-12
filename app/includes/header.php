<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AI Gateway | <?= e($pageTitle) ?></title>
  <link rel="stylesheet" href="styles.css?v=4">
</head>
<body>
  <a class="skip-link" href="#main">Skip to main content</a>
  <aside class="sidebar">
    <a class="brand" href="menu.php"><span class="brand-icon" aria-hidden="true">G</span> AI Gateway</a>
    <div class="workspace-label">WORKSPACE</div>
    <div class="nav-active"><span aria-hidden="true">▦</span> Usage calculator</div>
  </aside>
  <main id="main">
    <header class="topbar"><span>Workspace <span class="separator">/</span> <?= e($pageTitle) ?></span></header>
    <section class="page-heading">
      <div class="eyebrow">UNDERSTAND YOUR USAGE</div>
      <h1><?= e($heading) ?></h1>
      <p><?= e($subtitle) ?></p>
    </section>
    <div class="notice"><strong>Demonstration rates.</strong> Fictional gateway prices in MYR, using real model names as examples. Input and output tokens use one combined rate. No live API connection.</div>
