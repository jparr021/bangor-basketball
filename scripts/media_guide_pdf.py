"""Print the season's media guide (site/media-guide/<season>.html, made by the site build) to a PDF with
headless Google Chrome, into overrides/media_guide/, where the next build picks it up for the site.

Run after the site is built (build.sh does it last):
  .venv/bin/python scripts/media_guide_pdf.py          # only if the guide changed since the last print
  .venv/bin/python scripts/media_guide_pdf.py --force  # print it anyway

It needs Chrome (or Chromium), so it runs on a computer, not in Vercel's build, which has none: there it
says so and stops without failing the build. The PDF is committed with the data, so the live site serves the
copy printed last. It's reprinted only when the guide's page changed (a new game, a new bio), which keeps a
rebuild with no news from making a new PDF to commit.
"""
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
OUT_DIR = os.path.join(ROOT, "overrides", "media_guide")
META = os.path.join(OUT_DIR, "pdf.json")

CHROMES = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
           "/Applications/Chromium.app/Contents/MacOS/Chromium",
           "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
           "google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]


def find_chrome():
    for c in CHROMES:
        path = c if os.path.isabs(c) else shutil.which(c)
        if path and os.path.exists(path):
            return path
    return None


def main():
    force = "--force" in sys.argv
    with open(os.path.join(ROOT, "overrides", "current_season.json")) as f:
        season = json.load(f)["season"]
    page = os.path.join(SITE, "media-guide", f"{season}.html")
    if not os.path.exists(page):
        print(f"media guide PDF: {os.path.relpath(page, ROOT)} isn't built (run the site build first); skipped.")
        return
    with open(page, "rb") as f:
        html = f.read()
    if b'href="/static/' in html:
        print("media guide PDF: this build has site-root links (a Vercel build); skipped. Build locally to print it.")
        return
    # what the PDF is made from: the page, its stylesheet and every picture on it
    h = hashlib.sha256(html)
    with open(os.path.join(SITE, "static", "media-guide.css"), "rb") as f:
        h.update(f.read())
    for src in sorted(set(re.findall(rb'src="([^"?]+)', html))):
        p = os.path.normpath(os.path.join(os.path.dirname(page), src.decode()))
        if os.path.exists(p):
            with open(p, "rb") as f:
                h.update(f.read())
    digest = h.hexdigest()[:16]
    meta = {}
    if os.path.exists(META):
        with open(META) as f:
            meta = json.load(f)
    name = f"Bangor-Cardinals-{season}-Media-Guide.pdf"
    out = os.path.join(OUT_DIR, name)
    if not force and meta.get(season, {}).get("hash") == digest and os.path.exists(out):
        print("media guide PDF: no change since the last print.")
        return
    chrome = find_chrome()
    if not chrome:
        print("media guide PDF: Google Chrome isn't installed here; skipped. The site keeps the last PDF printed.")
        return
    os.makedirs(OUT_DIR, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_pdf = os.path.join(tmp, name)
        cmd = [chrome, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               f"--user-data-dir={os.path.join(tmp, 'profile')}", "--no-pdf-header-footer",
               "--run-all-compositor-stages-before-draw", "--virtual-time-budget=8000",
               f"--print-to-pdf={tmp_pdf}", "file://" + page]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if r.returncode != 0 or not os.path.exists(tmp_pdf):
            print("media guide PDF: Chrome couldn't print it.\n" + (r.stderr or r.stdout)[-2000:])
            sys.exit(1)
        shutil.move(tmp_pdf, out)
    with open(out, "rb") as f:
        pdf = f.read()
    pages = len(re.findall(rb"/Type\s*/Page[^s]", pdf))
    expected = html.count(b'class="page')
    if pages != expected:
        print(f"media guide PDF: warning: the PDF has {pages} pages but the guide has {expected}; "
              "a page's content may be running onto the next sheet. Open the online version to check.")
    m = re.search(rb'data-through="([0-9-]*)"', html)
    meta[season] = {"hash": digest, "printed": dt.date.today().isoformat(), "pages": pages,
                    "through": m.group(1).decode() if m else ""}
    with open(META, "w") as f:
        json.dump(meta, f, indent=1)
        f.write("\n")
    print(f"media guide PDF: printed {os.path.relpath(out, ROOT)} ({pages} pages, {len(pdf) / 1e6:.1f} MB).")
    # build the site again, so its media guide page offers the new PDF (the guide itself doesn't change)
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_site.py")], check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    main()
