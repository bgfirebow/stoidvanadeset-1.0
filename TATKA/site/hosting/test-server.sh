# Used by the tests: the hosting's PHP files in /tmp/www/shop on port 8000, as .htaccess serves them; letters go to /tmp/mail instead of the post
set -e
SITE_DIR=${SITE_DIR:-/tmp/www/shop}; mkdir -p "$SITE_DIR/private" /tmp/mail; chmod 777 /tmp/mail
if [ -d /src ]; then cp /src/hosting/{inquiry,api}.php "$SITE_DIR"; cp /src/hosting/private/lib.php "$SITE_DIR/private"; cp -r /src/wwwroot/static-data "$SITE_DIR"; fi
cd "$SITE_DIR"; for f in *.php private/lib.php; do php -l $f; done
cat > /tmp/sendmail.sh <<'X'
#!/bin/bash
echo "$@" > /tmp/mail/args; cat > /tmp/mail/letter.new; mv /tmp/mail/letter.new /tmp/mail/letter; chmod 666 /tmp/mail/*
X
chmod +x /tmp/sendmail.sh
cat > /tmp/router.php <<'X'
<?php
$p = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH); $dir = '/' . basename(getenv('SITE_DIR'));
if (preg_match("#^$dir/(private|(.*/)?\.)#", $p)) { http_response_code(403); return true; }
if (strpos($p, "$dir/api/") === 0) { $_SERVER['SCRIPT_NAME'] = "$dir/api.php"; require getenv('SITE_DIR') . '/api.php'; return true; }
return false;
X
export SITE_DIR PHP_CLI_SERVER_WORKERS=6
php -d sendmail_path="/tmp/sendmail.sh -t -i" -d upload_max_filesize=16M -d post_max_size=40M -d memory_limit=256M -S 0.0.0.0:8000 -t "$(dirname "$SITE_DIR")" /tmp/router.php > /tmp/log 2>&1 &
for i in $(seq 50); do curl -s -o /dev/null http://127.0.0.1:8000/ && break; sleep .1; done
fail=0
check() { if [ "$2" = "$3" ]; then echo "ok    $1"; else echo "WRONG $1: expected $2, got $3"; fail=1; fi; }
has() { if grep -qF -- "$2" "$3"; then echo "ok    $1"; else echo "WRONG $1: '$2' not found"; fail=1; fi; }
done_testing() { if grep -iE "warning|notice|deprecated|fatal" /tmp/log "$SITE_DIR/private/errors.log" 2>/dev/null; then fail=1; fi; exit $fail; }
