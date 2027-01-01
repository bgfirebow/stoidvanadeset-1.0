<?php
// Takes the inquiry form on the web hosting, where the C# server does not run, and sends it to the shop by email.
// Same checks and limits as POST /api/inquiries in Program.cs. Works with PHP 7.4 and newer.
// A copy of the text is kept in private/orders.php, in case the letter gets lost.

const SENDER = 'noreply@preotkrivanegk.com';
const MAX_FILES = 6;
const MAX_TOTAL = 15000000;   // all files together: bigger letters are refused by Gmail
const PER_HOUR = 8;           // inquiries from one address
const ALL_PER_HOUR = 60;      // inquiries from everybody, against floods
const TYPES = ['jpg', 'jpeg', 'png', 'heic', 'webp', 'pdf', 'dxf', 'dwg'];

function answer($status, $data) {
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: no-store');
    echo json_encode($data);
    exit;
}
function clip($v, $n) {
    $v = is_scalar($v) ? trim((string)$v) : '';
    if (!preg_match('//u', $v)) return '';   // not valid text
    return preg_match('/^.{0,' . $n . '}/us', $v, $m) ? $m[0] : '';
}
function line($v, $n) { return clip(preg_replace('/[\x00-\x1F\x7F]+/', ' ', is_scalar($v) ? (string)$v : ''), $n); }
function len($v) { return (int)preg_match_all('/./us', $v); }
function items($v) { return is_array($v) ? $v : []; }
function head($v) {   // text with Bulgarian letters in a mail header
    $out = [];
    foreach (array_chunk(preg_split('//u', $v, -1, PREG_SPLIT_NO_EMPTY), 18) as $part) $out[] = '=?UTF-8?B?' . base64_encode(implode('', $part)) . '?=';
    return implode("\n ", $out);
}

/** Counts this inquiry; false when there were too many in the last hour. */
function allowed($ip) {
    $f = @fopen(__DIR__ . '/private/limits.php', 'c+');
    if (!$f) return true;
    flock($f, LOCK_EX);
    $key = substr(hash('sha256', $ip . '|' . __FILE__), 0, 16);
    $now = time(); $all = 0; $mine = 0; $keep = [];
    foreach (explode("\n", (string)stream_get_contents($f)) as $l) {
        $p = explode(' ', trim($l));
        if (count($p) !== 2 || !ctype_digit($p[0]) || (int)$p[0] < $now - 3600) continue;
        $keep[] = $l; $all++; if ($p[1] === $key) $mine++;
    }
    $ok = $mine < PER_HOUR && $all < ALL_PER_HOUR;
    if ($ok) $keep[] = "$now $key";
    ftruncate($f, 0); rewind($f);
    fwrite($f, "<?php exit; ?>\n" . implode("\n", $keep) . "\n");
    fclose($f);
    return $ok;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Allow: POST'); answer(405, ['error' => 'post']); }
// only from our own pages
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '' && parse_url($origin, PHP_URL_HOST) !== parse_url('http://' . ($_SERVER['HTTP_HOST'] ?? ''), PHP_URL_HOST)) answer(403, ['error' => 'origin']);
if (!$_POST && (int)($_SERVER['CONTENT_LENGTH'] ?? 0) > 0) answer(413, ['error' => 'size']);   // more than post_max_size

$body = json_decode(is_string($_POST['payload'] ?? null) ? $_POST['payload'] : '', true);
if (!is_array($body)) answer(400, ['error' => 'payload']);
$c = items($body['customer'] ?? null);
$name = line($c['name'] ?? '', 120); $phone = line($c['phone'] ?? '', 40); $email = line($c['email'] ?? '', 160); $address = line($c['address'] ?? '', 300);
$message = clip(str_replace("\r", '', is_scalar($c['message'] ?? '') ? (string)($c['message'] ?? '') : ''), 3000);
if (len($name) < 2 || len($phone) < 5 || !filter_var($email, FILTER_VALIDATE_EMAIL) || len($address) < 5) answer(400, ['error' => 'fields']);

// files: sketches, photos, PDF, DXF/DWG
$attach = []; $total = 0;
$up = $_FILES['files'] ?? null;
foreach (items($up['name'] ?? null) as $i => $original) {
    if ($up['error'][$i] === UPLOAD_ERR_NO_FILE) continue;
    if ($up['error'][$i] !== UPLOAD_ERR_OK) answer(413, ['error' => 'size']);
    $ext = strtolower(pathinfo((string)$original, PATHINFO_EXTENSION));
    $total += $up['size'][$i];
    if (!in_array($ext, TYPES, true) || count($attach) >= MAX_FILES || $total > MAX_TOTAL || !is_uploaded_file($up['tmp_name'][$i])) answer(413, ['error' => 'size']);
    $attach['customer-' . (count($attach) + 1) . ".$ext"] = file_get_contents($up['tmp_name'][$i]);
}
$n = 0;
foreach (array_slice(items($body['snapshots'] ?? null), 0, 4) as $shot) {
    if (!is_string($shot) || !preg_match('#^data:image/(png|jpeg);base64,#', $shot, $m)) continue;
    $bytes = base64_decode(substr($shot, strlen($m[0])), true);
    if ($bytes === false || $total + strlen($bytes) > MAX_TOTAL + 3000000) continue;   // the pictures are an extra
    $total += strlen($bytes);
    $attach['view-' . ++$n . ($m[1] === 'png' ? '.png' : '.jpg')] = $bytes;
}

if (!allowed($_SERVER['REMOTE_ADDR'] ?? '')) answer(429, ['error' => 'rate']);

date_default_timezone_set('Europe/Sofia');
$id = 'W' . date('ymd') . '-' . strtoupper(bin2hex(random_bytes(2)));
$design = ($body['kind'] ?? '') === 'design';
$t = ['Дата: ' . date('d.m.Y H:i'), "Ново запитване $id (" . ($design ? 'каталог' : '3D модел') . ')',
      "Клиент: $name", "Телефон: $phone", "Имейл: $email", "Адрес: $address"];
$lat = $c['lat'] ?? null; $lng = $c['lng'] ?? null;
if ((is_float($lat) || is_int($lat)) && (is_float($lng) || is_int($lng)) && abs($lat) <= 90 && abs($lng) <= 180)
    $t[] = "Карта: https://www.openstreetmap.org/?mlat=$lat&mlon=$lng#map=17/$lat/$lng";
$here = 'https://' . preg_replace('/[^a-z0-9.\-:]/i', '', $_SERVER['HTTP_HOST'] ?? '') . rtrim(dirname($_SERVER['SCRIPT_NAME']), '/\\') . '/';
if ($design) {
    $designId = line($body['designId'] ?? '', 20);
    $t[] = "Дизайн: #$designId   Желан размер: " . line($body['requestedSize'] ?? '', 120);
    foreach (items(json_decode((string)@file_get_contents(__DIR__ . '/static-data/designs.json'), true)) as $d)
        if (($d['id'] ?? '') === $designId) $t[] = 'Снимка: ' . $here . $d['img'];
} else {
    $model = items($body['model'] ?? null);
    foreach (array_slice(items($model['summary'] ?? null), 0, 60) as $l) $t[] = ' • ' . line($l, 300);
}
$t[] = 'Монтаж: ' . (($body['installation'] ?? false) === true ? 'да' : 'не');
if ($message !== '') { $t[] = ''; $t[] = 'Съобщение:'; $t[] = $message; }
if (!$design && items($model['cutList'] ?? null)) {
    $t[] = ''; $t[] = 'Материали (брой × профил, дължина в мм):';
    foreach (array_slice($model['cutList'], 0, 200) as $l) {
        $l = items($l);
        $t[] = ' ' . line($l['qty'] ?? '', 10) . ' × ' . line($l['profile'] ?? '', 60) . ', ' . line($l['len'] ?? '', 12) . (isset($l['width']) ? ' × ' . line($l['width'], 12) : '') . '  ' . line($l['role'] ?? '', 60) . ' ' . line($l['angles'] ?? '', 20);
    }
}
if ($attach) { $t[] = ''; $t[] = 'Прикачени файлове: ' . count($attach); }
$text = implode("\n", $t) . "\n";

// hidden field that only robots fill in; kept as "suspected spam" because a browser's autofill can fill it too
$suspect = ($_POST['website'] ?? '') !== '';
$log = __DIR__ . '/private/orders.php';
$entry = ($suspect ? "[Вероятен спам]\n" : '') . str_replace('<?', '< ?', $text) . "\n----------------------------------------\n\n";
@file_put_contents($log, (is_file($log) ? '' : "<?php exit; ?>\n") . $entry, FILE_APPEND | LOCK_EX);
if ($suspect) answer(200, ['id' => $id]);

$config = items(json_decode((string)@file_get_contents(__DIR__ . '/static-data/config.json'), true));
$to = (string)($config['shop']['email'] ?? '');
if (!filter_var($to, FILTER_VALIDATE_EMAIL)) answer(500, ['error' => 'mail']);

$mark = 'sto12-' . bin2hex(random_bytes(12));
$mail = "--$mark\nContent-Type: text/plain; charset=UTF-8\nContent-Transfer-Encoding: base64\n\n" . chunk_split(base64_encode($text), 76, "\n");
foreach ($attach as $file => $bytes) {
    $type = ['png' => 'image/png', 'jpg' => 'image/jpeg', 'jpeg' => 'image/jpeg', 'pdf' => 'application/pdf'][pathinfo($file, PATHINFO_EXTENSION)] ?? 'application/octet-stream';
    $mail .= "--$mark\nContent-Type: $type; name=\"$file\"\nContent-Disposition: attachment; filename=\"$file\"\nContent-Transfer-Encoding: base64\n\n" . chunk_split(base64_encode($bytes), 76, "\n");
}
$mail .= "--$mark--\n";
$headers = 'From: ' . head('Сто и дванадесет – сайт') . ' <' . SENDER . ">\nReply-To: $email\nMIME-Version: 1.0\nContent-Type: multipart/mixed; boundary=\"$mark\"";
if (!@mail($to, head("Запитване $id — $name"), $mail, $headers, '-f' . SENDER)) answer(500, ['error' => 'mail']);
answer(200, ['id' => $id]);
