#!/bin/bash
# Tests the customers' accounts of the hosting (api.php) with made-up people. Run by .github/workflows/test-hosting.yml
. /src/hosting/test-server.sh
U=http://127.0.0.1:8000/shop; O='Origin: http://127.0.0.1:8000'
# call METHOD PATH COOKIES [JSON]: prints the status; the answer is in /tmp/answer
call() { curl -s -o /tmp/answer -w '%{http_code}' -X "$1" -H "$O" -b "/tmp/$3" -c "/tmp/$3" ${4:+--data-binary "$4"} "$U/api/$2"; }
sql() { php -r '$c = include "private/config.php"; foreach ((new PDO("sqlite:private/$c[db]"))->query($argv[1]) ?: [] as $r) echo implode("|", array_unique($r)), "\n";' "$1"; }
letter() { for i in $(seq 30); do [ -e /tmp/mail/letter ] && break; sleep .1; done; php -r '$m = file_get_contents("/tmp/mail/letter"); [$h, $b] = explode("\n\n", $m, 2); echo mb_decode_mimeheader($h), "\n"; preg_match("/base64\n\n(.*?)\n--/s", $b, $x); echo base64_decode($x[1]);' > /tmp/read; rm -f /tmp/mail/letter; }
forget() { sql "DELETE FROM attempts"; sql "DELETE FROM limits"; }

check "ready" 200 "$(call GET health none)"
check "not signed in" 401 "$(call GET account/me none)"
check "no inquiries without signing in" 401 "$(call GET account/inquiries none)"
P='Парола-1234'; ivan="{\"name\":\"Иван Тестов\",\"email\":\"Ivan@Example.com\",\"phone\":\"0888\",\"password\":\"$P\",\"remember\":true}"
check "another site" 403 "$(curl -s -o /dev/null -w '%{http_code}' -H 'Origin: https://example.com' -d "$ivan" $U/api/account/register)"
check "no address of the page" 403 "$(curl -s -o /dev/null -w '%{http_code}' -d "$ivan" $U/api/account/register)"
for p in short1! alllower-1234 ALLUPPER-1234 NoSymbol1234; do check "weak password $p" 400 "$(call POST account/register none "{\"name\":\"Иван\",\"email\":\"a@example.com\",\"password\":\"$p\"}")"; done
check "wrong email" 400 "$(call POST account/register none "{\"name\":\"Иван\",\"email\":\"x y@example.com\",\"password\":\"$P\"}")"
check "odd data" 400 "$(call POST account/register none '{"name":["a"],"email":{"b":1},"password":5}')"
check "not JSON" 400 "$(call POST account/register none 'name=1')"
check "register" 200 "$(call POST account/register ivan "$ivan")"
has "answer" '"email":"ivan@example.com","name":"Иван Тестов"' /tmp/answer
check "no password in the answer" 0 "$(grep -cE 'hash|\$2y|Парола' /tmp/answer || true)"
check "cookie only for the site's folder, hidden from scripts" 1 "$(grep -c '^#HttpOnly_127.0.0.1	FALSE	/shop/	' /tmp/ivan)"
check "signed in" 200 "$(call GET account/me ivan)"
check "the same email again" 409 "$(call POST account/register none "${ivan/Ivan@/IVAN@}")"
check "second customer" 200 "$(call POST account/register maria "{\"name\":\"Мария <b>x</b>\",\"email\":\"maria@example.com\",\"password\":\"$P\"}")"

check "details" 200 "$(call PUT account/me ivan '{"name":"Иван Петров","phone":"0899 1","address":"София\nул. Пробна 1"}')"
has "details saved" '"name":"Иван Петров","phone":"0899 1","address":"София\nул. Пробна 1"' /tmp/answer
check "empty name" 400 "$(call PUT account/me ivan '{"name":" "}')"

design=$(php -r 'echo json_decode(file_get_contents("static-data/designs.json"), true)[0]["id"];')
send() { curl -s -H "$O" -b "/tmp/$1" --form-string "payload={\"kind\":\"design\",\"designId\":\"$design\",\"installation\":true,\"customer\":{\"name\":\"Иван Петров\",\"phone\":\"0888000\",\"email\":\"ivan@example.com\",\"address\":\"София 1\"}}" --form-string "website=$2" $U/inquiry.php | sed 's/.*"id":"\([^"]*\)".*/\1/'; }
A=$(send ivan); letter; B=$(send ivan); send none > /dev/null; C=$(send ivan spam)
check "my inquiries" 200 "$(call GET account/inquiries ivan)"
check "three of them, newest first or the same second" 3 "$(grep -o '"canCancel":true' /tmp/answer | wc -l)"
has "the design" "\"design\":{\"id\":\"$design\",\"cat\":" /tmp/answer
has "looks like any other, also when suspected" "$C" /tmp/answer
call GET account/inquiries maria > /dev/null; check "others do not see them" '[]' "$(cat /tmp/answer)"
check "others cannot cancel them" 404 "$(call POST account/inquiries/$A/cancel maria)"
check "nobody without signing in" 401 "$(call POST account/inquiries/$A/cancel none)"
rm -f /tmp/mail/letter; check "cancel" 200 "$(call POST account/inquiries/$A/cancel ivan)"
letter; has "the shop gets a letter" "Отказано запитване $A" /tmp/read
check "cancel again" 200 "$(call POST account/inquiries/$A/cancel ivan)"
sql "UPDATE orders SET status = 'accepted' WHERE id = '$B'"
check "accepted ones cannot be cancelled" 409 "$(call POST account/inquiries/$B/cancel ivan)"
check "strange number" 404 "$(call POST "account/inquiries/W000000-0000/cancel" ivan)"

check "wrong password" 401 "$(call POST account/login x '{"email":"ivan@example.com","password":"no"}')"
check "unknown email, the same answer" 401 "$(call POST account/login x '{"email":"nobody@example.com","password":"no"}')"
check "injection" 401 "$(call POST account/login x "{\"email\":\"' OR 1=1 --\",\"password\":\"x\"}")"
check "right password" 200 "$(call POST account/login phone "{\"email\":\"ivan@example.com\",\"password\":\"$P\"}")"
check "without \"remember me\" the cookie ends with the browser" 0 "$(awk '/sto12_user/ {print $5}' /tmp/phone)"
t() { curl -s -o /dev/null -w '%{time_total}' -H "$O" -d "$1" $U/api/account/login; }
forget; K=$(t '{"email":"ivan@example.com","password":"no"}'); N=$(t '{"email":"nobody@example.com","password":"no"}')
check "an unknown email takes as long ($K, $N s)" yes "$(php -r 'echo min($argv[1], $argv[2]) > max($argv[1], $argv[2]) / 3 ? "yes" : "no";' $K $N)"

N='Нова+Парола9'
check "change password, wrong current" 400 "$(call POST account/password ivan "{\"current\":\"no\",\"new\":\"$N\"}")"
check "change password, weak" 400 "$(call POST account/password ivan "{\"current\":\"$P\",\"new\":\"weak\"}")"
check "change password" 200 "$(call POST account/password ivan "{\"current\":\"$P\",\"new\":\"$N\"}")"
check "stays signed in here" 200 "$(call GET account/me ivan)"
check "signed out on the other device" 401 "$(call GET account/me phone)"
check "old password stops" 401 "$(call POST account/login x "{\"email\":\"ivan@example.com\",\"password\":\"$P\"}")"

rm -f /tmp/mail/letter
check "forgotten, unknown email" 200 "$(call POST account/forgot none '{"email":"nobody@example.com"}')"; cp /tmp/answer /tmp/unknown; sleep .5
check "no letter" no "$([ -e /tmp/mail/letter ] && echo yes || echo no)"
check "forgotten" 200 "$(call POST account/forgot none '{"email":"ivan@example.com","lang":"bg"}')"; check "the same answer" "$(cat /tmp/unknown)" "$(cat /tmp/answer)"
letter; has "letter to the customer" "To: ivan@example.com" /tmp/read; has "link only to our address" "https://preotkrivanegk.com/stoidvanadeset/account.html?reset=" /tmp/read
T=$(grep -o 'reset=[0-9a-f]*' /tmp/read | cut -d= -f2)
check "the link is not kept readable" 0 "$(grep -rlF "$T" private | wc -l)"
call GET "account/reset?token=$T" none > /dev/null; check "link is valid" '{"valid":true}' "$(cat /tmp/answer)"
call GET "account/reset?token[]=x" none > /dev/null; check "odd link" '{"valid":false}' "$(cat /tmp/answer)"
check "new password" 200 "$(call POST account/reset reset "{\"token\":\"$T\",\"password\":\"$P\"}")"
check "signed in with it" 200 "$(call GET account/me reset)"; check "signed out elsewhere" 401 "$(call GET account/me ivan)"
check "the link works once" 400 "$(call POST account/reset none "{\"token\":\"$T\",\"password\":\"$P\"}")"
call POST account/forgot none '{"email":"ivan@example.com"}' > /dev/null; letter; T=$(grep -o 'reset=[0-9a-f]*' /tmp/read | cut -d= -f2); sql "UPDATE resets SET expires = 1"
check "an old link" 400 "$(call POST account/reset none "{\"token\":\"$T\",\"password\":\"$P\"}")"
for i in 1 2 3; do call POST account/forgot none '{"email":"x@example.com"}' > /dev/null; done
check "too many letters asked" 429 "$(call POST account/forgot none '{"email":"x@example.com"}')"

forget; for i in $(seq 12); do curl -s -o /dev/null -w '%{http_code}\n' -H "$O" -d '{"email":"maria@example.com","password":"no"}' $U/api/account/login & done > /tmp/many; wait $(jobs -p | tail -n +2)
check "12 guesses at once: only 5 are tried" 5 "$(grep -c 401 /tmp/many)"
check "locked, also with the right password" 429 "$(call POST account/login x "{\"email\":\"maria@example.com\",\"password\":\"$P\"}")"
sql "UPDATE attempts SET at = at - 901"; check "15 minutes later" 200 "$(call POST account/login x "{\"email\":\"maria@example.com\",\"password\":\"$P\"}")"
sql "UPDATE users SET disabled = 1 WHERE login = 'maria@example.com'"
check "blocked account" 403 "$(call POST account/login x "{\"email\":\"maria@example.com\",\"password\":\"$P\"}")"; check "and its open pages" 401 "$(call GET account/me maria)"
check "sign out" 200 "$(call POST account/logout reset)"; check "signed out" 401 "$(call GET account/me reset)"
sql "UPDATE users SET disabled = 0"; call POST account/login old "{\"email\":\"ivan@example.com\",\"password\":\"$P\"}" > /dev/null; sql "UPDATE sessions SET expires = 1"
check "a sign-in that ran out" 401 "$(call GET account/me old)"
check "no readable password or cookie in the database" 0 "$(grep -rlF -e "$P" -e "$(awk '/sto12_user/ {print $7}' /tmp/old)" private | wc -l)"
check "database has a secret name" 1 "$(ls private | grep -cE '^accounts-[0-9a-f]{32}\.db$')"
check "folder is closed" 403 "$(curl -s -o /dev/null -w '%{http_code}' $U/private/config.php)"
check "unknown address" 404 "$(call GET account/nothing none)"
done_testing
