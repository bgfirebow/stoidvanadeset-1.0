"""Uploads the site made by build.py to the web hosting over FTPS (explicit TLS). Run by GitHub Actions.

    python deploy.py FOLDER            upload what changed
    python deploy.py FOLDER --check    only check the connection, without signing in

Settings come from the environment: FTP_HOST, FTP_TLS_NAME (the name on the server's certificate),
FTP_USERNAME, FTP_PASSWORD, SITE_URL.

The hosting is shared with another site, so this never touches a file it did not upload itself:
.deploy.json on the server lists what was uploaded, and only those files are replaced or deleted.
The logs of a public repository are public too: no passwords, user names or foreign file names are printed.
"""
import ftplib
import hashlib
import io
import json
import os
import queue
import re
import secrets
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

LIST = ".deploy.json"
CANDIDATES = ["", "stoidvanadeset", "public_html/stoidvanadeset"]   # where the site's folder can be for this FTP user
HOST_FILES = {".", "..", ".ftpquota", ".well-known", "cgi-bin", "error_log"}   # made by the hosting itself
WORKERS = 4
SAVE_EVERY = 60
ERRORS = (ftplib.Error, OSError, EOFError)


class Tls(ssl.SSLSocket):
    """Some servers close the data connection without the TLS goodbye. That a file is complete is known from their "226" answer."""

    def unwrap(self):
        try:
            return super().unwrap()
        except (OSError, ValueError):
            return self


class Ftp(ftplib.FTP_TLS):
    """Checks the certificate against its own name, and uses one TLS session for all connections, as some servers require."""

    def start(self, login=True):
        self.encoding = "utf-8"
        self.connect(os.environ["FTP_HOST"], int(os.environ.get("FTP_PORT") or 21), timeout=60)
        self.host = os.environ.get("FTP_TLS_NAME") or os.environ["FTP_HOST"]
        self.auth()
        if login:
            self.login(os.environ["FTP_USERNAME"], os.environ["FTP_PASSWORD"], secure=False)
            self.prot_p()
        return self

    def ntransfercmd(self, cmd, rest=None):
        conn, size = ftplib.FTP.ntransfercmd(self, cmd, rest)
        if self._prot_p:
            conn = self.context.wrap_socket(conn, server_hostname=self.host, session=self.sock.session)
        return conn, size

    def put(self, path, data):
        self.storbinary("STOR " + path, io.BytesIO(data), 1 << 16)

    def put_over(self, path, data):
        """Replaces a file in one step, so visitors never get half of it."""
        self.put(path + ".new", data)
        self.rename(path + ".new", path)

    def get(self, path):
        out = io.BytesIO()
        self.retrbinary("RETR " + path, out.write)
        return out.getvalue()

    def names(self, path):
        try:
            return {n for n, _ in self.mlsd(path or ".")}
        except ftplib.error_perm:
            return {n.rsplit("/", 1)[-1] for n in self.nlst(path or ".")}


def stop(text):
    print("::error::" + text)
    sys.exit(1)


def context():
    ctx = ssl.create_default_context(cafile=os.environ.get("FTP_CA_FILE"))
    ctx.sslsocket_class = Tls
    return ctx


def fetch(url):
    """(status, headers, body) of a page."""
    req = urllib.request.Request(url, headers={"User-Agent": "site-deploy", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, b""
    except OSError as e:
        return 0, {}, str(e).encode()


def find_folder(ftp, site):
    """The folder that SITE_URL shows, and the list of files uploaded there before."""
    why = []
    for folder in CANDIDATES:
        pre = folder + "/" if folder else ""
        try:
            there = ftp.names(folder)
        except ftplib.error_perm:
            continue
        if LIST in there:
            return pre, json.loads(ftp.get(pre + LIST))["files"]
        foreign = there - HOST_FILES
        if foreign & {"wp-config.php", "wp-content", "public_html", "stoidvanadeset"}:
            continue   # another site, or a folder above ours
        # not used by this program yet: is it the folder the address shows?
        name = f"check-{secrets.token_hex(8)}.txt"
        ftp.put(pre + name, name.encode())
        try:
            shown = fetch(site + name)[2] == name.encode()
        finally:
            ftp.delete(pre + name)
        if not shown:
            why.append("a folder was found, but it is not the one the site's address shows")
        elif foreign:
            known = sorted(foreign & {".htaccess", "index.html", "index.php", "default.html"})
            why.append(f"the folder already has {len(foreign)} things in it that this program did not upload {known or ''}")
        else:
            return pre, {}
    stop("Nothing was uploaded: " + ("; ".join(why) or "the site's folder was not found") + ".")


def upload(pre, root, todo, known, done):
    """Uploads the files with a few connections at once. Returns the number that failed."""
    work = queue.Queue()
    for f in todo:
        work.put(f)
    lock, failed = threading.Lock(), []

    def run():
        ftp = None
        while True:
            try:
                f = work.get_nowait()
            except queue.Empty:
                break
            data = (root / f).read_bytes()
            for attempt in range(5):
                try:
                    ftp = ftp or Ftp(context=context()).start()
                    (ftp.put_over if f in known else ftp.put)(pre + f, data)
                    with lock:
                        done[f] = hashlib.sha256(data).hexdigest()
                    break
                except ERRORS as e:
                    if ftp:
                        ftp.close()
                    ftp = None
                    print(f"  {f}: {type(e).__name__}, try {attempt + 1}")
                    time.sleep(3 * (attempt + 1))
            else:
                with lock:
                    failed.append(f)
        if ftp:
            try:
                ftp.quit()
            except ERRORS:
                pass

    threads = [threading.Thread(target=run, daemon=True) for _ in range(WORKERS)]
    for t in threads:
        t.start()
    return threads, lock, failed


def check_site(site, root):
    """The pages must open from the internet as they were uploaded, and the private files must not."""
    bad = []
    model = min((root / "models").glob("*.glb"), key=lambda p: p.stat().st_size).relative_to(root).as_posix()
    for f in ["", "catalog.html", "builder.html", "account.html", "js/common.js", "static-data/designs.json", model]:
        status, _, body = fetch(site + f)
        if status != 200 or body != (root / (f or "index.html")).read_bytes():
            bad.append(f"{f or 'home page'} ({status})")
    for f in [LIST, ".htaccess", ".user.ini", "private/orders.php", "private/config.php", "private/lib.php", "private/", "error_log"]:
        status, _, _ = fetch(site + f)
        if status not in (403, 404):
            bad.append(f"{f} can be opened ({status})")
    # the form answers only to a sent inquiry, the accounts only to who is signed in
    for f, right in [("inquiry.php", 405), ("api/health", 200), ("api/account/me", 401)]:
        status, _, _ = fetch(site + f)
        if status != right:
            bad.append(f"{f} ({status})")
    return bad


def main():
    root = Path(sys.argv[1])
    if "--check" in sys.argv:
        ftp = Ftp(context=context()).start(login=False)
        print("The FTP server answers and its certificate is valid.")
        ftp.close()
        return
    for k in ("FTP_HOST", "FTP_USERNAME", "FTP_PASSWORD", "SITE_URL"):
        if not os.environ.get(k):
            stop(f"{k} is missing. Add it in the repository: Settings > Secrets and variables > Actions.")
        if os.environ[k] != os.environ[k].strip():   # easily copied along, and the server would refuse it
            print(f"{k} begins or ends with a space or a new line; it is used without it.")
            os.environ[k] = os.environ[k].strip()
    site = os.environ["SITE_URL"].rstrip("/") + "/"
    local = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}
    if "index.html" not in local or len(local) < 100:
        stop("The prepared site is not complete.")

    try:
        ftp = Ftp(context=context()).start()
    except ftplib.error_perm as e:
        reply = str(e).replace(os.environ["FTP_USERNAME"], "***").replace(os.environ["FTP_PASSWORD"], "***")
        stop(f"The FTP server refused to sign in. Its answer: {reply}")
    pre, before = find_folder(ftp, site)
    done = dict(before)

    def save():
        ftp.put_over(pre + LIST, json.dumps({"files": done}, sort_keys=True).encode())

    save()
    todo = [f for f, h in local.items() if before.get(f) != h]
    gone = [f for f in before if f not in local and not re.search(r"(^|/)\.\.(/|$)|^/", f)]
    # settings first, pages last: a new page never points to something that is not there yet
    order = lambda f: (0 if f.startswith((".", "private/")) else 2 if f.endswith(".html") else 1, f)
    size = sum((root / f).stat().st_size for f in todo)
    print(f"{len(local)} files in the site: {len(todo)} to upload ({size / 1e6:.1f} MB), {len(gone)} to delete")

    made = {""}
    have = {d for f in before for d in parents(f)}
    for folder in sorted({d for f in todo for d in parents(f)} - have - made):
        try:
            ftp.mkd(pre + folder)
        except ftplib.error_perm:
            pass   # there already, from an interrupted upload

    failed = []
    for step in (0, 1, 2):
        part = sorted((f for f in todo if order(f)[0] == step), key=order)
        if not part or failed:
            continue
        threads, lock, failed = upload(pre, root, part, before, done)
        last = time.time()
        while any(t.is_alive() for t in threads):
            time.sleep(1)
            if time.time() - last > SAVE_EVERY:   # an interrupted upload goes on from here the next time
                with lock:
                    count = sum(done.get(f) == local[f] for f in todo)
                    try:
                        save()
                    except ERRORS:
                        ftp = Ftp(context=context()).start()
                        save()
                print(f"  {count} of {len(todo)} uploaded")
                last = time.time()
    if not failed:
        for f in gone:
            try:
                ftp.delete(pre + f)
            except ftplib.error_perm:
                pass   # gone already
            done.pop(f, None)
    try:
        save()
    except ERRORS:
        ftp = Ftp(context=context()).start()
        save()
    ftp.quit()
    if failed:
        stop(f"{len(failed)} files could not be uploaded, for example {failed[0]}. Run the job again: it goes on from here.")

    for attempt in range(4):
        bad = check_site(site, root)
        if not bad:
            print(f"Done: {site} shows the new version.")
            return
        time.sleep(10)
    stop("Uploaded, but the site does not open as it should: " + ", ".join(bad))


def parents(f):
    parts = f.split("/")[:-1]
    return ["/".join(parts[:i + 1]) for i in range(len(parts))]


if __name__ == "__main__":
    main()
