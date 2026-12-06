let schemaReady = false;
async function ensureSchema(db) {
  if (schemaReady) return;
  await db.batch([
    db.prepare("CREATE TABLE IF NOT EXISTS counters (id INTEGER PRIMARY KEY, pv INTEGER NOT NULL DEFAULT 0, uv INTEGER NOT NULL DEFAULT 0)"),
    db.prepare("CREATE TABLE IF NOT EXISTS visitors (ip_hash TEXT PRIMARY KEY, first_seen TEXT NOT NULL)"),
    db.prepare("INSERT OR IGNORE INTO counters (id, pv, uv) VALUES (1, 0, 0)")
  ]);
  schemaReady = true;
}
async function sha256Hex(s) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return Array.from(new Uint8Array(buf)).slice(0, 12).map((b) => b.toString(16).padStart(2, "0")).join("");
}
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const headers = {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "Access-Control-Allow-Origin": "https://lysheon.github.io",
      "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
      "Vary": "Origin"
    };
    if (url.pathname === "/favicon.ico") return new Response(null, { status: 204 });
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers });
    if (request.method === "HEAD") return new Response(null, { status: 200, headers });
    try {
      await ensureSchema(env.DB);
      const ip = request.headers.get("CF-Connecting-IP") || request.headers.get("X-Forwarded-For") || "unknown";
      const ipHash = await sha256Hex("interview-notes-uv-v1:" + ip);
      const today = new Date().toISOString().slice(0, 10);
      const ins = await env.DB.prepare("INSERT OR IGNORE INTO visitors (ip_hash, first_seen) VALUES (?, ?)").bind(ipHash, today).run();
      const uvDelta = ins?.meta?.changes > 0 ? 1 : 0;
      const row = await env.DB.prepare("UPDATE counters SET pv = pv + 1, uv = uv + ? WHERE id = 1 RETURNING pv, uv").bind(uvDelta).first();
      return new Response(JSON.stringify({ pv: Number(row?.pv || 0), uv: Number(row?.uv || 0) }), { status: 200, headers });
    } catch (err) {
      return new Response(JSON.stringify({ error: String(err) }), { status: 500, headers });
    }
  }
};
