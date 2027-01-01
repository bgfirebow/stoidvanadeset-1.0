#!/bin/bash
# Tests inquiry.php with a made-up customer; letters go to a file instead of the post. Run by .github/workflows/test-inquiry.yml
set -e
mkdir -p /tmp/www/shop /tmp/mail; cd /tmp/www/shop
cp /src/hosting/inquiry.php .; cp -r /src/wwwroot/static-data .; mkdir private
php -l inquiry.php
cat > /tmp/sendmail.sh <<'X'
#!/bin/bash
echo "$@" > /tmp/mail/args; cat > /tmp/mail/letter
X
chmod +x /tmp/sendmail.sh
php -d sendmail_path="/tmp/sendmail.sh -t -i" -d upload_max_filesize=16M -d post_max_size=40M -d memory_limit=256M -S 127.0.0.1:8000 -t /tmp/www > /tmp/log 2>&1 &
sleep 1
U=http://127.0.0.1:8000/shop/inquiry.php; fail=0
check() { if [ "$2" = "$3" ]; then echo "ok    $1"; else echo "WRONG $1: expected $2, got $3"; fail=1; fi; }
has() { if grep -qF -- "$2" "$3"; then echo "ok    $1"; else echo "WRONG $1: '$2' not found"; fail=1; fi; }
post() { rm -f /tmp/mail/*; curl -s -o /tmp/answer -w '%{http_code}' "$@" "$U"; }
customer='"customer":{"name":"Иван Тестов\nBcc: x@example.com","phone":"0888 000 000","email":"ivan@example.com","address":"София, ул. Пробна 1","lat":42.7,"lng":23.3,"message":"Здравейте!\nВтори ред <?php echo 1; ?>"}'
design=$(php -r 'echo json_decode(file_get_contents("static-data/designs.json"), true)[0]["id"];')
head -c 300000 /dev/urandom > /tmp/a.jpg; cp /tmp/a.jpg /tmp/a.exe; head -c 15500000 /dev/zero > /tmp/big.pdf
cat > /tmp/read.php <<'X'
<?php   // opens the letter as a mail program does
[$h, $b] = explode("\n\n", file_get_contents('/tmp/mail/letter'), 2);
echo mb_decode_mimeheader($h), "\n====\n";
preg_match('/boundary="([^"]+)"/', $h, $m);
foreach (array_slice(explode('--' . $m[1], $b), 1, -1) as $part) {
    [$ph, $pb] = explode("\n\n", ltrim($part, "\n"), 2); $data = base64_decode($pb);
    echo strpos($ph, 'text/plain') ? $data : preg_replace('/.*filename="([^"]+)".*/s', '$1', $ph) . ' ' . strlen($data) . ' ' . md5($data) . "\n";
}
X

check "opened in the browser" 405 "$(curl -s -o /dev/null -w '%{http_code}' $U)"
check "empty form" 400 "$(post -F payload=)"
check "missing fields" 400 "$(post -F 'payload={"kind":"design","customer":{"name":"A"}}')"
check "odd data" 400 "$(post -F 'payload={"customer":{"name":["x"],"phone":{},"email":5,"address":null}}')"
check "another site" 403 "$(post -H 'Origin: https://example.com' --form-string "payload={\"kind\":\"design\",$customer}")"
check "file of a wrong type" 413 "$(post --form-string "payload={\"kind\":\"design\",$customer}" -F "files[]=@/tmp/a.exe")"
check "files too big" 413 "$(post --form-string "payload={\"kind\":\"design\",$customer}" -F "files[]=@/tmp/big.pdf")"
[ -e /tmp/mail/letter ] && { echo "WRONG a letter was sent"; fail=1; }

check "catalogue inquiry" 200 "$(post -H 'Origin: http://127.0.0.1:8000' --form-string "payload={\"kind\":\"design\",\"designId\":\"$design\",\"requestedSize\":\"120 × 90\",\"installation\":true,$customer}" -F website= -F "files[]=@/tmp/a.jpg;filename=скица.jpg")"
php /tmp/read.php > /tmp/read; cat /tmp/answer /tmp/read; echo
has "recipient" "To: $(php -r 'echo json_decode(file_get_contents("static-data/config.json"), true)["shop"]["email"];')" /tmp/read
has "subject" "— Иван Тестов Bcc: x@example.com" /tmp/read
check "no extra recipient" 0 "$(grep -c '^Bcc' /tmp/mail/letter || true)"
has "reply goes to the customer" "Reply-To: ivan@example.com" /tmp/read
has "installation" "Монтаж: да" /tmp/read
has "photo" "Снимка: https://127.0.0.1:8000/shop/img/catalog/" /tmp/read
has "customer's file" "customer-1.jpg 300000 $(md5sum < /tmp/a.jpg | cut -d' ' -f1)" /tmp/read
has "answer" '{"id":"W' /tmp/answer

shot="data:image/jpeg;base64,$(head -c 60000 /tmp/a.jpg | base64 -w0)"
echo "{\"kind\":\"builder\",$customer,\"model\":{\"summary\":[\"Модел: Пробен (x-1, снимка #d0001)\"],\"cutList\":[{\"profile\":\"Шина 26×7\",\"len\":45,\"qty\":6,\"angles\":\"\",\"role\":\"прав\"}]},\"snapshots\":[\"$shot\",\"$shot\",5]}" > /tmp/p.json
check "3D inquiry" 200 "$(post -F "payload=</tmp/p.json")"
php /tmp/read.php > /tmp/read; sed -n '/====/,$p' /tmp/read
has "summary" " • Модел: Пробен" /tmp/read
has "materials" "6 × Шина 26×7, 45" /tmp/read
has "3D pictures" "view-2.jpg 60000" /tmp/read

check "robot" 200 "$(post --form-string "payload={\"kind\":\"design\",$customer}" -F website=spam)"
check "no letter from a robot" no "$([ -e /tmp/mail/letter ] && echo yes || echo no)"
check "saved copies show nothing when opened" "" "$(curl -s http://127.0.0.1:8000/shop/private/orders.php | tr -d '\n')"
check "three saved copies" 3 "$(grep -c 'Клиент: Иван' private/orders.php)"
check "no code in the copies" 1 "$(grep -c '<?' private/orders.php)"
for i in 4 5 6 7 8; do post --form-string "payload={\"kind\":\"design\",$customer}" > /dev/null; done
check "too many in an hour" 429 "$(post --form-string "payload={\"kind\":\"design\",$customer}")"
printf '#!/bin/bash\nexit 1\n' > /tmp/sendmail.sh; rm private/limits.php
check "the post does not work" 500 "$(post --form-string "payload={\"kind\":\"design\",$customer}")"
grep -iE "warning|notice|error|deprecated" /tmp/log && fail=1
exit $fail
