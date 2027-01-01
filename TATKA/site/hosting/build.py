"""Makes the copy of the site for the web hosting (plain files + PHP, no C# server).

    python build.py OUTPUT_FOLDER

Takes ../wwwroot without the pages that need the C# server (owner panel, accounts), switches the
pages to hosting mode (HOSTED in js/common.js) and adds the files for the web server from this folder.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "wwwroot"
SKIP = {"admin.html", "account.html", "js/admin.js", "js/account.js"}   # work only with the C# server
ADD = [".htaccess", ".user.ini", "api.php", "inquiry.php", "private/.htaccess"]
SWITCH = ("export const HOSTED = false;", "export const HOSTED = true;")


def main():
    out = Path(sys.argv[1])
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty")
    count = 0
    for src in sorted(ROOT.rglob("*")):
        rel = src.relative_to(ROOT).as_posix()
        if not src.is_file() or rel in SKIP:
            continue
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        count += 1
    for rel in ADD:
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HERE / rel, out / rel)
    common = out / "js/common.js"
    text = common.read_text(encoding="utf-8")
    if text.count(SWITCH[0]) != 1:
        sys.exit("js/common.js: the HOSTED line was not found")
    common.write_text(text.replace(*SWITCH), encoding="utf-8", newline="\n")
    print(f"{count + len(ADD)} files ready in {out}")


if __name__ == "__main__":
    main()
