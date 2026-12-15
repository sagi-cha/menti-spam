// Cloudflare Worker CORS proxy for Mentimeter (used by the GitHub Pages build).
// Deploy: dash.cloudflare.com -> Workers & Pages -> Create -> paste this file -> Deploy.
// Then paste the workers.dev URL into the "Proxy URL" field on the page.
//
// Accepts POST JSON: { url, method, headers, body }
// Only proxies https://www.menti.com/* and returns { status, body }.
export default {
  async fetch(request) {
    const cors = {
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
      "Access-Control-Allow-Headers": "*",
    };
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });

    let payload;
    try { payload = await request.json(); } catch { payload = {}; }
    const target = payload.url || "";
    if (!target.startsWith("https://www.menti.com/")) {
      return Response.json({ status: 403, body: "forbidden host" }, { headers: cors });
    }

    const headers = new Headers();
    headers.set("User-Agent", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36");
    headers.set("Accept", "application/json");
    if (payload.body != null) headers.set("Content-Type", "application/json");
    for (const [k, v] of Object.entries(payload.headers || {})) {
      if (["x-identifier", "mmjs-build-version"].includes(k.toLowerCase())) headers.set(k, v);
    }

    try {
      const upstream = await fetch(target, {
        method: payload.method || "GET",
        headers,
        body: payload.body != null ? JSON.stringify(payload.body) : undefined,
      });
      const text = await upstream.text();
      return Response.json({ status: upstream.status, body: text }, { headers: cors });
    } catch (e) {
      return Response.json({ status: 502, body: String(e) }, { headers: cors });
    }
  },
};
