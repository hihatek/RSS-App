"""Fetch RSS feeds into _site/feeds/<id>.xml so the app can read them from its own origin (no CORS).

If a feed can't be fetched (some sites time out from GitHub's servers now and then), the copy
from the currently published site is kept, so the app never loses a feed for one bad run.
"""
import gzip
import os
import pathlib
import sys
import time
import urllib.request

# id must match the feed id used in index.html
FEEDS = {
    "tvp": "https://sport.tvp.pl/rss",
    "polsat": "https://www.polsatnews.pl/rss/sport.xml",
    "bbc": "https://feeds.bbci.co.uk/sport/rss.xml",
    "bbcfoot": "https://feeds.bbci.co.uk/sport/football/rss.xml",
    "sky": "https://www.skysports.com/rss/12040",
    "guardian": "https://www.theguardian.com/uk/sport/rss",
    "indy": "https://www.independent.co.uk/sport/rss",
}
PAGES_URL = os.environ.get("PAGES_URL", "https://hihatek.github.io/RSS-App/").rstrip("/") + "/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept": "application/rss+xml, application/xml, text/xml, */*",
    "Accept-Language": "pl,en;q=0.8",
}


def get(url, timeout):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    if data[:2] == b"\x1f\x8b":  # some sites (e.g. The Independent) send gzip unasked
        data = gzip.decompress(data)
    low = data[:20000].lower()
    if not any(tag in low for tag in (b"<rss", b"<feed", b"<rdf", b"<channel")):
        raise ValueError("response is not a feed: " + data[:120].decode("utf-8", "replace").replace("\n", " "))
    return data


out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site") / "feeds"
out.mkdir(parents=True, exist_ok=True)

ok = 0
for fid, url in FEEDS.items():
    data, err = None, None
    for attempt in range(3):  # retry: timeouts are usually temporary
        try:
            data = get(url, timeout=25)
            break
        except Exception as e:
            err = e
            time.sleep(5)
    if data:
        print(f"OK   {fid}: {len(data)} bytes")
    else:
        try:
            data = get(PAGES_URL + f"feeds/{fid}.xml", timeout=20)
            print(f"KEPT {fid}: fetch failed ({err}), kept last published copy")
        except Exception as e2:
            print(f"FAIL {fid}: {err}; no previous copy ({e2})")
    if data:
        (out / f"{fid}.xml").write_bytes(data)
        ok += 1

if ok == 0:
    sys.exit("No feeds fetched")
