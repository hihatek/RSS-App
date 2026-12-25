"""Fetch RSS feeds into _site/feeds/<id>.xml so the app can read them from its own origin (no CORS)."""
import gzip
import pathlib
import sys
import urllib.request

# id must match the feed id used in index.html
FEEDS = {
    "tvp": "https://sport.tvp.pl/rss",
    "interia": "https://sport.interia.pl/feed",
    "polsat": "https://www.polsatnews.pl/rss/sport.xml",
    "bbc": "https://feeds.bbci.co.uk/sport/rss.xml",
    "bbcfoot": "https://feeds.bbci.co.uk/sport/football/rss.xml",
    "sky": "https://www.skysports.com/rss/12040",
    "guardian": "https://www.theguardian.com/uk/sport/rss",
    "indy": "https://www.independent.co.uk/sport/rss",
}

out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site") / "feeds"
out.mkdir(parents=True, exist_ok=True)

ok = 0
for fid, url in FEEDS.items():
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (SportNews RSS reader)",
            "Accept": "application/rss+xml, application/xml, text/xml, */*",
        })
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
        if data[:2] == b"\x1f\x8b":  # some sites (e.g. The Independent) send gzip unasked
            data = gzip.decompress(data)
        low = data[:20000].lower()
        if not any(tag in low for tag in (b"<rss", b"<feed", b"<rdf", b"<channel")):
            raise ValueError("response is not a feed: " + data[:120].decode("utf-8", "replace").replace("\n", " "))
        (out / f"{fid}.xml").write_bytes(data)
        ok += 1
        print(f"OK   {fid}: {len(data)} bytes")
    except Exception as e:  # one failing feed must not stop the others
        print(f"FAIL {fid}: {e}")

if ok == 0:
    sys.exit("No feeds fetched")
