"""Package the web app for upload to eceozgecakir.com/HackTheCure/mucilage-signal/.

In the repo the app lives in web/ and reads ../data/. On the website it sits in one
folder, so this copies the web files to the folder root, puts only the data the app
reads next to them (risk.json and the yearly history files) and points the app at data/.

Writes:
  dist/mucilage-signal/       the folder to upload (index.html, about.html, data/, ...)
  dist/mucilage-signal.zip    the same folder zipped, for Hostinger's File Manager

Run:  python3 scripts/build_site.py
"""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SITE = DIST / "mucilage-signal"
WEB_FILES = ["index.html", "about.html", "app.js", "i18n.js", "style.css"]


def main():
    shutil.rmtree(DIST, ignore_errors=True)
    (SITE / "data").mkdir(parents=True)

    for name in WEB_FILES:
        shutil.copy(ROOT / "web" / name, SITE / name)
    app = SITE / "app.js"
    app.write_text(app.read_text().replace('"../data/', '"data/').replace("`../data/", "`data/"))

    shutil.copy(ROOT / "data" / "risk.json", SITE / "data" / "risk.json")
    shutil.copytree(ROOT / "data" / "history", SITE / "data" / "history")

    archive = shutil.make_archive(str(DIST / "mucilage-signal"), "zip", DIST, "mucilage-signal")
    size = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file()) / 1e6
    print(f"Built {SITE} ({size:.1f} MB) and {archive}")


if __name__ == "__main__":
    main()
