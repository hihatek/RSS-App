// Cloudflare Worker: CORS proxy for RSS feeds
// Usage from the app:  https://<your-worker>.workers.dev/?url={url}
// Only hosts in ALLOWED can be fetched, so the worker can't be abused as an open proxy.

const ALLOWED = [
  'sport.tvp.pl',
  'www.polsatnews.pl',
  'feeds.bbci.co.uk',
  'www.skysports.com',
  'www.theguardian.com',
  'www.independent.co.uk',
  // add more feed hosts here, e.g. 'www.przegladsportowy.pl'
]

export default {
  async fetch(request) {
    const cors = {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET, OPTIONS',
    };
    if (request.method === 'OPTIONS') return new Response(null, { headers: cors });

    const target = new URL(request.url).searchParams.get('url');
    if (!target) return new Response('Missing ?url=', { status: 400, headers: cors });

    let u;
    try { u = new URL(target); } catch { return new Response('Bad url', { status: 400, headers: cors }); }
    if (u.protocol !== 'https:' && u.protocol !== 'http:') return new Response('Bad protocol', { status: 400, headers: cors });
    if (!ALLOWED.includes(u.hostname)) return new Response('Host not allowed', { status: 403, headers: cors });

    const res = await fetch(u.toString(), {
      headers: { 'User-Agent': 'Mozilla/5.0 (RSS reader)', 'Accept': 'application/rss+xml, application/xml, text/xml, */*' },
      cf: { cacheTtl: 60, cacheEverything: true }, // cache 1 min at the edge
    });

    const headers = new Headers(cors);
    headers.set('Content-Type', res.headers.get('Content-Type') || 'application/xml');
    headers.set('Cache-Control', 'no-store');
    return new Response(res.body, { status: res.status, headers });
  },
};
