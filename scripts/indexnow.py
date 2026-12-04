import os, json, subprocess, time, urllib.request, urllib.error
from pathlib import Path
import xml.etree.ElementTree as ET

BASE = "https://mvpstudio1983.github.io/MySWITCH/"
KEY = "a2a42e8c8c684d8da98516e3401ceaec"
KEY_URL = BASE + KEY + ".txt"
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
all_urls = {e.text for e in ET.parse("sitemap.xml").findall("s:url/s:loc", ns) if e.text and e.text.startswith(BASE)}
before = os.getenv("BEFORE", "")
if os.getenv("EVENT") == "workflow_dispatch" or not before or set(before) == {"0"}:
    urls = all_urls
else:
    changed = subprocess.check_output(["git", "diff", "--name-only", before, "HEAD"], text=True).splitlines()
    urls = {BASE + (p[:-10] if p.endswith("index.html") else p) for p in changed if p == "index.html" or p.endswith("/index.html")}
    urls = {u for u in urls if u in all_urls or not Path(u[len(BASE):] + "index.html").exists()}
if not urls:
    print("No changed page URLs.")
    raise SystemExit(0)

def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"MySWITCH-IndexNow/1.0", "Cache-Control":"no-cache"}), timeout=20) as r:
        return r.read()

# Wait for the public site to match the checked-out pages before notifying.
for attempt in range(20):
    try:
        assert fetch(KEY_URL).decode().strip() == KEY
        for url in sorted(urls):
            p = Path(url[len(BASE):] + "index.html")
            if p.exists():
                assert fetch(url) == p.read_bytes(), url
            else:
                try:
                    fetch(url)
                except urllib.error.HTTPError as e:
                    if e.code not in (404,410): raise
                else:
                    raise RuntimeError("Deleted URL still available: " + url)
        break
    except Exception as e:
        print("Publication not ready:", e)
        if attempt == 19: raise
        time.sleep(20)
payload = {"host":"mvpstudio1983.github.io","key":KEY,"keyLocation":KEY_URL,"urlList":sorted(urls)}
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(payload).encode(), headers={"Content-Type":"application/json; charset=utf-8"}, method="POST")
with urllib.request.urlopen(req,timeout=30) as r:
    print("IndexNow HTTP", r.status, "URLs:", len(urls))
    if r.status not in (200,202): raise RuntimeError("Unexpected status")
