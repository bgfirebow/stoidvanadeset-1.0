<?php
// Accounts of the customers on the web hosting, where the C# server does not run.
// For now only says whether this hosting has everything they need.
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
$missing = [];
foreach (['pdo_sqlite', 'json', 'pcre', 'hash', 'filter'] as $x) if (!extension_loaded($x)) $missing[] = $x;
foreach (['mail', 'random_bytes', 'password_hash', 'flock'] as $x) if (!function_exists($x)) $missing[] = $x;
if (!is_writable(__DIR__ . '/private')) $missing[] = 'private';
if (!$missing) {
    try {
        $f = __DIR__ . '/private/test-' . bin2hex(random_bytes(8)) . '.db';
        $db = new PDO('sqlite:' . $f, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
        $db->exec('CREATE TABLE t (a INTEGER)'); $db = null;
    } catch (Exception $e) { $missing[] = 'database'; }
    @unlink($f);
}
echo json_encode(['ok' => !$missing, 'missing' => $missing, 'finish' => function_exists('litespeed_finish_request') || function_exists('fastcgi_finish_request'), 'https' => ($_SERVER['HTTPS'] ?? '') !== '']);
