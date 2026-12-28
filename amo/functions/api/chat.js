// Server-side proxy to the AMO agent worker, so the widget can talk to it
// from our own origin (the worker does not send CORS headers).
const WORKER = "https://amo-agent.abdelaalmoustafaofficial.workers.dev/api/chat";

export async function onRequest(context) {
  const { request } = context;
  const incoming = new URL(request.url);
  const target = new URL(WORKER);
  target.search = incoming.search;

  const init = {
    method: request.method,
    headers: { "content-type": request.headers.get("content-type") || "application/json" },
  };
  if (request.method === "POST") init.body = await request.text();

  try {
    const res = await fetch(target.toString(), init);
    const body = await res.text();
    return new Response(body, {
      status: res.status,
      headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
    });
  } catch (err) {
    return new Response(JSON.stringify({ reply: "مش قادر أرد دلوقتي، جرّب تاني بعد شوية." }), {
      status: 200,
      headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
    });
  }
}
