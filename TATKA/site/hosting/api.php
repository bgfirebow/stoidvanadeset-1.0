<?php
// Accounts of the customers on the web hosting, where the C# server does not run (.htaccess sends api/... here).
// Same requests, answers and rules as /api/account/* in Program.cs and Accounts.cs. Works with PHP 7.4 and newer.
require __DIR__ . '/private/lib.php';

const FAIL_WINDOW = 900, MAX_FAILS = 5, MAX_FAILS_ANYWHERE = 20;

function text($body, $k, $n) { return is_string($body[$k] ?? null) ? line($body[$k], $n) : ''; }
function email_of($body) { return function_exists('mb_strtolower') ? mb_strtolower(text($body, 'email', 160), 'UTF-8') : strtolower(text($body, 'email', 160)); }
function password_of($body, $k = 'password') { return is_string($body[$k] ?? null) ? $body[$k] : ''; }
function deny() { answer(401, ['error' => 'auth']); }
function me($u) {
    return ['id' => (int)$u['id'], 'email' => $u['login'], 'name' => $u['name'], 'phone' => $u['phone'], 'address' => $u['address'], 'created' => date('c', $u['created'])];
}
function user($id) { return run('SELECT * FROM users WHERE id = ?', [$id])->fetch(); }

/** 8–200 characters with at least one capital letter, one small letter and one symbol (the page checks the same). */
function password_ok($p) {
    return len($p) >= 8 && len($p) <= 200 && preg_match('/\p{Lu}/u', $p) && preg_match('/\p{Ll}/u', $p) && preg_match('/[^\p{L}\p{N}\s]/u', $p);
}
// bcrypt reads only 72 bytes, so it gets a fixed-length digest of the whole password
function digest($p) { return base64_encode(hash('sha384', $p, true)); }
function hash_password($p) { return password_hash(digest($p), PASSWORD_BCRYPT, ['cost' => 11]); }

function start_session($u, $remember) {
    $token = bin2hex(random_bytes(32)); $life = $remember ? 30 * 86400 : 86400;
    run('INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?)', [token_hash($token), $u['id'], time(), time() + $life, ip(), clip($_SERVER['HTTP_USER_AGENT'] ?? '', 300)]);
    set_cookie($token, $remember ? time() + $life : 0);
}
function set_cookie($value, $expires) {
    setcookie(COOKIE, $value, ['expires' => $expires, 'path' => rtrim(dirname($_SERVER['SCRIPT_NAME']), '/\\') . '/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true, 'samesite' => 'Lax']);
}

/**
 * Lock-out, as in Accounts.cs: 5 mistakes from one address in 15 minutes, or 20 for one login from anywhere (except for
 * addresses that have signed in to it before). A successful sign-in clears the earlier mistakes.
 */
function is_locked($login) {
    $rows = run("SELECT login, ip, ok, reason FROM attempts WHERE at > ? AND (login = ? OR ip = ?) AND (ok = 1 OR reason = 'wrong') ORDER BY id", [time() - FAIL_WINDOW, $login, ip()])->fetchAll();
    $here = []; $fails = 0;
    foreach ($rows as $a) {
        $k = strtolower($a['login']);
        if ($a['ip'] === ip()) $here[$k] = $a['ok'] ? 0 : ($here[$k] ?? 0) + 1;
        if ($k === strtolower($login)) $fails = $a['reason'] === 'reset' ? 0 : $fails + ($a['ok'] ? 0 : 1);
    }
    if (array_sum($here) >= MAX_FAILS) return true;
    return $fails >= MAX_FAILS_ANYWHERE && !run('SELECT 1 FROM attempts WHERE ok = 1 AND login = ? AND ip = ? LIMIT 1', [$login, ip()])->fetchColumn();
}
function log_attempt($login, $userId, $ok, $reason) {
    run('INSERT INTO attempts (login, user_id, at, ok, ip, reason) VALUES (?, ?, ?, ?, ?, ?)', [$login, $userId, time(), $ok ? 1 : 0, ip(), $reason]);
    return db()->lastInsertId();
}
/** Checks a password: [result, account]. The try counts as a mistake until it is known to be right, so many at once cannot slip past the count. */
function login($login, $password, $record = true) {
    $try = alone(function () use ($login) {
        if (is_locked($login)) { log_attempt($login, null, false, 'locked'); return 0; }
        return log_attempt($login, null, false, 'wrong');
    });
    if (!$try) return ['locked', null];
    $u = run('SELECT * FROM users WHERE login = ?', [$login])->fetch();
    // an unknown email takes as long as a known one
    $right = password_verify(digest($password), $u ? $u['hash'] : '$2y$11$abcdefghijklmnopqrstuuJ0yZ1Gg0mQwQbV0Hn3s5mJwP8oW6c1W');
    if (!$u || !$right) { if ($u) run('UPDATE attempts SET user_id = ? WHERE id = ?', [$u['id'], $try]); return ['wrong', null]; }
    if ($u['disabled']) { run("UPDATE attempts SET user_id = ?, reason = 'disabled' WHERE id = ?", [$u['id'], $try]); return ['disabled', null]; }
    if (!$record) { run('DELETE FROM attempts WHERE id = ?', [$try]); return ['ok', $u]; }
    run("UPDATE attempts SET user_id = ?, ok = 1, reason = '' WHERE id = ?", [$u['id'], $try]);
    run('UPDATE users SET last_login = ? WHERE id = ?', [time(), $u['id']]);
    return ['ok', $u];
}
function new_password($id, $password, $keep = '') {
    run('UPDATE users SET hash = ? WHERE id = ?', [hash_password($password), $id]);
    run('DELETE FROM sessions WHERE user_id = ? AND token <> ?', [$id, token_hash($keep)]);
}
function valid_reset($token) {
    return is_string($token) && preg_match('/^[0-9a-f]{64}$/', $token) ? run('SELECT * FROM resets WHERE token = ? AND expires > ?', [token_hash($token), time()])->fetch() : false;
}

// ---------- requests ----------

$routes = [
    'GET health' => function () { db(); answer(200, ['ok' => is_writable(__DIR__ . '/private') && function_exists('mail')]); },

    'POST account/register' => function ($b) {
        $email = email_of($b); $name = text($b, 'name', 120); $password = password_of($b);
        if (!filter_var($email, FILTER_VALIDATE_EMAIL) || len($name) < 2) answer(400, ['error' => 'fields']);
        if (!password_ok($password)) answer(400, ['error' => 'weak']);
        if (!allowed('register', 10)) answer(429, ['error' => 'rate']);
        try { run('INSERT INTO users (login, name, phone, hash, created, last_login) VALUES (?, ?, ?, ?, ?, ?)', [$email, $name, text($b, 'phone', 40), hash_password($password), time(), time()]); }
        catch (PDOException $e) { if ($e->getCode() == 23000) answer(409, ['error' => 'exists']); throw $e; }   // the email is taken
        $u = user(db()->lastInsertId());
        log_attempt($email, $u['id'], true, '');
        start_session($u, ($b['remember'] ?? false) === true);
        answer(200, me($u));
    },

    'POST account/login' => function ($b) {
        [$result, $u] = login(email_of($b), password_of($b));
        if ($result === 'locked') answer(429, ['error' => 'locked']);
        if ($result === 'disabled') answer(403, ['error' => 'disabled']);
        if (!$u) deny();
        start_session($u, ($b['remember'] ?? false) === true);
        answer(200, me($u));
    },

    'POST account/logout' => function () {
        $t = $_COOKIE[COOKIE] ?? '';
        if (is_string($t) && $t !== '') run('DELETE FROM sessions WHERE token = ?', [token_hash($t)]);
        set_cookie('', 1);
        answer(200, ['ok' => true]);
    },

    // always the same answer, and before the letter goes, so the form does not show who has an account
    'POST account/forgot' => function ($b) {
        if (!allowed('forgot', 5)) answer(429, ['error' => 'rate']);
        $u = run('SELECT * FROM users WHERE login = ? AND disabled = 0', [email_of($b)])->fetch();
        $token = bin2hex(random_bytes(32));
        $send = $u && alone(function () use ($u, $token) {   // at most 3 links an hour for one account
            if (run('SELECT COUNT(*) FROM resets WHERE user_id = ? AND created > ?', [$u['id'], time() - 3600])->fetchColumn() >= 3) return false;
            run('INSERT INTO resets VALUES (?, ?, ?, ?, ?)', [token_hash($token), $u['id'], time(), time() + 3600, ip()]);
            return true;
        });
        respond(200, ['ok' => true]); finish();
        if (!$send) exit;
        $link = SITE . "account.html?reset=$token"; $shop = (string)(shop()['name'] ?? ''); $en = ($b['lang'] ?? '') === 'en';
        $sent = send_mail($u['login'], $en ? "$shop: reset your password" : "$shop: нова парола",
            $en ? "Hello {$u['name']},\n\nTo choose a new password open this link (valid for 1 hour):\n$link\n\nIf you did not ask for this, just ignore this email.\n"
                : "Здравейте, {$u['name']},\n\nЗа да изберете нова парола, отворете този линк (валиден 1 час):\n$link\n\nАко не сте поискали това, просто игнорирайте писмото.\n", [], shop_mail());
        if (!$sent) error_log('sto12: the letter for a new password was not sent');
        exit;
    },

    'GET account/reset' => function () { answer(200, ['valid' => (bool)valid_reset($_GET['token'] ?? '')]); },

    'POST account/reset' => function ($b) {
        $password = password_of($b);
        if (!password_ok($password)) answer(400, ['error' => 'weak']);
        $id = alone(function () use ($b) {   // a link works once, and ends the other links for the account
            $r = valid_reset($b['token'] ?? '');
            if (!$r) return 0;
            run('DELETE FROM resets WHERE user_id = ?', [$r['user_id']]);
            return $r['user_id'];
        });
        $u = $id ? user($id) : null;
        if (!$u || $u['disabled']) answer(400, ['error' => 'expired']);
        new_password($id, $password);
        run('UPDATE users SET last_login = ? WHERE id = ?', [time(), $id]);
        log_attempt($u['login'], $id, true, 'reset');
        start_session($u, false);
        answer(200, me($u));
    },

    'GET account/me' => function () { $u = signed_in(); if (!$u) deny(); answer(200, me($u)); },

    'PUT account/me' => function ($b) {
        $u = signed_in(); if (!$u) deny();
        $name = text($b, 'name', 120);
        if (len($name) < 2) answer(400, ['error' => 'fields']);
        $address = is_string($b['address'] ?? null) ? clip($b['address'], 300) : '';
        run('UPDATE users SET name = ?, phone = ?, address = ? WHERE id = ?', [$name, text($b, 'phone', 40), $address, $u['id']]);
        answer(200, me(user($u['id'])));
    },

    'POST account/password' => function ($b) {
        $u = signed_in(); if (!$u) deny();
        $result = login($u['login'], password_of($b, 'current'), false)[0];   // the same lock-out as when signing in
        if ($result === 'locked') answer(429, ['error' => 'locked']);
        if ($result !== 'ok') answer(400, ['error' => 'wrong']);
        if (!password_ok(password_of($b, 'new'))) answer(400, ['error' => 'weak']);
        new_password($u['id'], password_of($b, 'new'), $_COOKIE[COOKIE]);
        answer(200, ['ok' => true]);
    },

    // the customer's own inquiries, newest first
    'GET account/inquiries' => function () {
        $u = signed_in(); if (!$u) deny();
        $designs = []; foreach (site_data('designs') as $d) $designs[$d['id']] = array_intersect_key($d, array_flip(['id', 'cat', 'sub', 'titleBg', 'titleEn']));
        $out = [];
        foreach (run('SELECT * FROM orders WHERE user_id = ? ORDER BY created DESC, id DESC', [$u['id']]) as $q)
            $out[] = ['id' => $q['id'], 'created' => date('c', $q['created']), 'status' => $q['status'], 'kind' => $q['kind'], 'designId' => $q['design_id'],
                      'installation' => (bool)$q['installation'], 'title' => $q['title'], 'design' => $designs[$q['design_id']] ?? null, 'canCancel' => in_array($q['status'], ['new', 'contacted', 'quoted'], true)];
        answer(200, $out);
    },
];

/** A customer may cancel their own inquiry until the shop accepts it; the shop gets a letter. */
function cancel_order($id) {
    $u = signed_in(); if (!$u) deny();
    $done = run("UPDATE orders SET status = 'cancelled', cancelled = ? WHERE id = ? AND user_id = ? AND status IN ('new', 'contacted', 'quoted')", [time(), $id, $u['id']])->rowCount();
    $q = run('SELECT * FROM orders WHERE id = ? AND user_id = ?', [$id, $u['id']])->fetch();
    if (!$q) answer(404, ['error' => 'missing']);
    if (!$done) answer($q['status'] === 'cancelled' ? 200 : 409, ['error' => 'accepted', 'status' => $q['status']]);
    respond(200, ['status' => 'cancelled']); finish();
    send_mail(shop_mail(), "Отказано запитване $id — {$q['name']}", "Клиентът отказа запитване $id от профила си.\nДата на отказа: " . date('d.m.Y H:i')
        . "\n\nКлиент: {$q['name']}\nТелефон: {$q['phone']}\nИмейл: {$q['email']}\n", [], $q['email']);
    exit;
}

try {
    $method = $_SERVER['REQUEST_METHOD'];
    $path = (string)parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
    $route = preg_match('#/api/([A-Za-z0-9/-]+)$#', $path, $m) ? $m[1] : '';
    // changes are made only by our own pages
    if ($method !== 'GET' && own_page() !== true) answer(403, ['error' => 'origin']);
    $raw = $method === 'GET' ? '' : (string)file_get_contents('php://input', false, null, 0, 20001);
    if (strlen($raw) > 20000) answer(413, ['error' => 'size']);
    $body = $raw === '' ? [] : json_decode($raw, true);
    if (!is_array($body)) answer(400, ['error' => 'bad']);
    if ($method === 'POST' && preg_match('#^account/inquiries/(W\d{6}-[0-9A-F]{4})/cancel$#', $route, $m)) cancel_order($m[1]);
    if (!isset($routes["$method $route"])) answer(404, ['error' => 'missing']);
    $routes["$method $route"]($body);
} catch (Throwable $e) {
    error_log('sto12: ' . get_class($e) . ' ' . $e->getMessage() . ' in ' . basename($e->getFile()) . ':' . $e->getLine());
    if (!headers_sent()) answer(500, ['error' => 'server']);
}
