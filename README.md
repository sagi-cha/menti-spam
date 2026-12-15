# menti-spam

Client-side page to submit N random answers to a Mentimeter poll.

- Paste any `https://www.menti.com/<code>` URL, click **Load poll**, set the count, click **Submit random answers**.
- Scales are randomized within their range; an optional fixed-value field and Stop button are included.
- A fresh identifier is fetched per submission (`POST /core/identifiers`), since Mentimeter rejects repeat votes from the same identifier.

## Why a proxy?

The page itself runs entirely in your browser. Mentimeter's API only sends CORS headers for its own origin (`www.menti.com`), so the browser blocks reading responses from a static GitHub Pages origin. A tiny relay adds the CORS headers; all voting logic still runs client-side. The relay is only needed for the GitHub Pages build.

Order of attempts in the page:

1. User-supplied proxy URL (see `worker.js`)
2. Same-origin `/proxy` (when running `server.py` locally)
3. Direct fetch (only works when the page itself is served from menti.com)
4. Public CORS proxies (allorigins, codetabs, corsproxy.io) — flaky, may be down

## Reliable setup: Cloudflare Worker

1. dash.cloudflare.com → Workers & Pages → Create Worker → paste `worker.js` → Deploy
2. Copy the `*.workers.dev` URL into the **Proxy URL** field on the page

## Local / tunnel setup

```bash
python3 server.py   # serves index.html + same-origin /proxy on :8000
cloudflared tunnel --url http://127.0.0.1:8000
```

## GitHub Pages

Published via GitHub Actions (`.github/workflows/pages.yml`) on push to `main`.
