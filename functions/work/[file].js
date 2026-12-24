// Serve the two portfolio reels with HTTP Range support (206),
// so iOS Safari can play them and visitors can seek.
const ALLOWED = new Set(["smokery-reel.mp4", "pier88-reel.mp4"]);

export async function onRequest(context) {
  const { request, env, params } = context;
  try {
    const name = Array.isArray(params.file) ? params.file.join("/") : params.file;
    if (!ALLOWED.has(name)) return env.ASSETS.fetch(request);

    const url = new URL(request.url);
    const assetRes = await env.ASSETS.fetch(new Request(url.toString(), { method: "GET" }));
    if (!assetRes.ok) return env.ASSETS.fetch(request);

    const buf = await assetRes.arrayBuffer();
    const size = buf.byteLength;
    const headers = {
      "Content-Type": "video/mp4",
      "Accept-Ranges": "bytes",
      "Cache-Control": "public, max-age=3600",
    };

    if (request.method === "HEAD") {
      return new Response(null, {
        status: 200,
        headers: { ...headers, "Content-Length": String(size) },
      });
    }

    const range = request.headers.get("Range") || request.headers.get("range");
    if (range) {
      const m = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
      if (m) {
        let start = m[1] === "" ? null : parseInt(m[1], 10);
        let end = m[2] === "" ? null : parseInt(m[2], 10);
        if (start === null && end !== null) {
          start = Math.max(0, size - end);
          end = size - 1;
        }
        if (start !== null && end === null) end = size - 1;
        if (start === null || start >= size || end < start) {
          return new Response(null, {
            status: 416,
            headers: { ...headers, "Content-Range": "bytes */" + size },
          });
        }
        end = Math.min(end, size - 1);
        const chunk = buf.slice(start, end + 1);
        return new Response(chunk, {
          status: 206,
          headers: {
            ...headers,
            "Content-Range": "bytes " + start + "-" + end + "/" + size,
            "Content-Length": String(chunk.byteLength),
          },
        });
      }
    }

    return new Response(buf, {
      status: 200,
      headers: { ...headers, "Content-Length": String(size) },
    });
  } catch (err) {
    return env.ASSETS.fetch(request);
  }
}
