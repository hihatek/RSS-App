# Sport News

A small RSS reader for Polish and British sport news (TVP Sport, Interia, Polsat News, BBC Sport, Sky Sports, The Guardian, The Independent), built as a single HTML page for Android.

- App: https://hihatek.github.io/RSS-App/
- Install: open the link in Chrome on your phone → ⋮ → **Add to Home screen**.
- Feeds and CORS proxies can be changed in the app's Settings (⚙).

## Optional: your own CORS proxy

`worker/rss-proxy-worker.js` is a Cloudflare Worker that fetches only the feed hosts in its `ALLOWED` list.
Deploy it, then put `https://<your-worker>.workers.dev/?url={url}` on the first line of Settings → CORS proxies.
