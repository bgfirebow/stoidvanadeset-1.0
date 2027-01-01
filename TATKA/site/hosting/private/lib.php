<?php
// Shared by api.php and inquiry.php on the web hosting: answers, letters, and the accounts database.
// The database is a SQLite file in this folder. Nothing here can be opened from the internet (.htaccess), and the
// name of the file is random besides (config.php, made on the first use), so it cannot be guessed either.

const SITE = 'https://preotkrivanegk.com/stoidvanadeset/';   // links in letters use only this, never what the browser says
const SENDER = 'noreply@preotkrivanegk.com';
const COOKIE = 'sto12_user';

date_default_timezone_set('Europe/Sofia');
ini_set('display_errors', '0');
ini_set('log_errors', '1'); ini_set('error_log', __DIR__ . '/errors.log');   // not in the folder everybody sees

// ---------- answers and input ----------

function respond($status, $data) {
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    echo json_encode($data, JSON_UNESCAPED_UNICODE);
}
function answer($status, $data) { respond($status, $data); exit; }
/** Lets the visitor go on while the rest (a letter) is still being done. */
function finish() {
    if (function_exists('litespeed_finish_request')) litespeed_finish_request();
    elseif (function_exists('fastcgi_finish_request')) fastcgi_finish_request();
}
function clip($v, $n) {
    $v = is_scalar($v) ? trim((string)$v) : '';
    return preg_match('/^.{0,' . $n . '}/us', $v, $m) ? $m[0] : '';   // '' also when it is not valid text
}
function line($v, $n) { return clip(preg_replace('/[\x00-\x1F\x7F]+/', ' ', is_scalar($v) ? (string)$v : ''), $n); }
function len($v) { return (int)preg_match_all('/./us', $v); }
function items($v) { return is_array($v) ? $v : []; }
function ip() { return (string)($_SERVER['REMOTE_ADDR'] ?? '?'); }
function site_data($name) { return items(json_decode((string)@file_get_contents(dirname(__DIR__) . "/static-data/$name.json"), true)); }

/** Whether the request comes from a page of this site (null: the browser did not say). */
function own_page() {
    $origin = $_SERVER['HTTP_ORIGIN'] ?? '';
    if ($origin === '') return null;
    return parse_url($origin, PHP_URL_HOST) === parse_url('http://' . ($_SERVER['HTTP_HOST'] ?? ''), PHP_URL_HOST);
}

// ---------- letters ----------

function head($v) {   // text with Bulgarian letters in a mail header
    $out = [];
    foreach (array_chunk(preg_split('//u', $v, -1, PREG_SPLIT_NO_EMPTY), 18) as $part) $out[] = '=?UTF-8?B?' . base64_encode(implode('', $part)) . '?=';
    return implode("\n ", $out);
}
/** @param array $attach file name => content */
function send_mail($to, $subject, $text, $attach = [], $replyTo = '') {
    if (!filter_var($to, FILTER_VALIDATE_EMAIL)) return false;
    $mark = 'sto12-' . bin2hex(random_bytes(12));
    $mail = "--$mark\nContent-Type: text/plain; charset=UTF-8\nContent-Transfer-Encoding: base64\n\n" . chunk_split(base64_encode($text), 76, "\n");
    foreach ($attach as $file => $bytes) {
        $type = ['png' => 'image/png', 'jpg' => 'image/jpeg', 'jpeg' => 'image/jpeg', 'pdf' => 'application/pdf'][pathinfo($file, PATHINFO_EXTENSION)] ?? 'application/octet-stream';
        $mail .= "--$mark\nContent-Type: $type; name=\"$file\"\nContent-Disposition: attachment; filename=\"$file\"\nContent-Transfer-Encoding: base64\n\n" . chunk_split(base64_encode($bytes), 76, "\n");
    }
    $mail .= "--$mark--\n";
    $headers = 'From: ' . head('Сто и дванадесет – сайт') . ' <' . SENDER . '>'
        . (filter_var($replyTo, FILTER_VALIDATE_EMAIL) ? "\nReply-To: $replyTo" : '')
        . "\nMIME-Version: 1.0\nContent-Type: multipart/mixed; boundary=\"$mark\"";
    return @mail($to, head($subject), $mail, $headers, '-f' . SENDER);
}
function shop() { return items(site_data('config')['shop'] ?? null); }
function shop_mail() { return (string)(shop()['email'] ?? ''); }

// ---------- database ----------

function db() {
    static $db = null;
    if ($db) return $db;
    umask(0077);
    $f = @fopen(__DIR__ . '/config.php', 'x');   // only the very first request makes it
    if ($f) { fwrite($f, "<?php return ['db' => 'accounts-" . bin2hex(random_bytes(16)) . ".db'];\n"); fclose($f); }
    for ($i = 0; $i < 20 && !is_array($cfg = @include __DIR__ . '/config.php'); $i++) usleep(100000);
    if (!is_array($cfg)) throw new RuntimeException('config.php');
    $db = new PDO('sqlite:' . __DIR__ . '/' . $cfg['db'], null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
    $db->exec('PRAGMA busy_timeout = 8000'); $db->exec('PRAGMA foreign_keys = ON');
    if ((int)$db->query('PRAGMA user_version')->fetchColumn() < 1) $db->exec("
        BEGIN IMMEDIATE;
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, login TEXT NOT NULL UNIQUE COLLATE NOCASE, name TEXT NOT NULL, phone TEXT NOT NULL DEFAULT '',
            address TEXT NOT NULL DEFAULT '', hash TEXT NOT NULL, created INTEGER NOT NULL, last_login INTEGER, disabled INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, created INTEGER NOT NULL, expires INTEGER NOT NULL, ip TEXT NOT NULL, agent TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS resets (
            token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, created INTEGER NOT NULL, expires INTEGER NOT NULL, ip TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT, login TEXT NOT NULL COLLATE NOCASE, user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
            at INTEGER NOT NULL, ok INTEGER NOT NULL, ip TEXT NOT NULL, reason TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS attempts_at ON attempts(at);
        CREATE TABLE IF NOT EXISTS limits (what TEXT NOT NULL, ip TEXT NOT NULL, at INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY, user_id INTEGER REFERENCES users(id) ON DELETE SET NULL, created INTEGER NOT NULL, status TEXT NOT NULL, kind TEXT NOT NULL,
            design_id TEXT NOT NULL, title TEXT NOT NULL, installation INTEGER NOT NULL, name TEXT NOT NULL, phone TEXT NOT NULL, email TEXT NOT NULL, cancelled INTEGER);
        CREATE INDEX IF NOT EXISTS orders_user ON orders(user_id);
        PRAGMA user_version = 1;
        COMMIT;");
    if (random_int(1, 50) === 1) {   // old rows go away by themselves
        run('DELETE FROM sessions WHERE expires < ?', [time()]); run('DELETE FROM resets WHERE expires < ?', [time() - 3600]);
        run('DELETE FROM limits WHERE at < ?', [time() - 86400]); run('DELETE FROM attempts WHERE at < ?', [time() - 180 * 86400]);
    }
    return $db;
}
function run($sql, $args = []) { $s = db()->prepare($sql); $s->execute($args); return $s; }
/** Runs $work so that no other request changes the database meanwhile. */
function alone($work) {
    db()->exec('BEGIN IMMEDIATE');
    try { $r = $work(); db()->exec('COMMIT'); return $r; }
    catch (Throwable $e) { db()->exec('ROLLBACK'); throw $e; }
}
/** Counts a request; false when this address made $max of them in the last hour. */
function allowed($what, $max) {
    return alone(function () use ($what, $max) {
        if (run('SELECT COUNT(*) FROM limits WHERE what = ? AND ip = ? AND at > ?', [$what, ip(), time() - 3600])->fetchColumn() >= $max) return false;
        run('INSERT INTO limits VALUES (?, ?, ?)', [$what, ip(), time()]);
        return true;
    });
}

// ---------- who is signed in (only a hash of the cookie is kept) ----------

function token_hash($t) { return hash('sha256', $t); }
/** The customer signed in with this browser, or null. */
function signed_in() {
    $t = $_COOKIE[COOKIE] ?? '';
    if (!is_string($t) || !preg_match('/^[0-9a-f]{64}$/', $t)) return null;
    return run('SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ? AND s.expires > ? AND u.disabled = 0', [token_hash($t), time()])->fetch() ?: null;
}
