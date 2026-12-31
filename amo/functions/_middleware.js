// Injects the GA4 tag into every HTML page at the edge.
// Loads immediately (async in <head>) so fast visits are counted, and runs on 404s too.
const GA_TAG = `
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
gtag('js',new Date());gtag('config','G-JN5VPPV3KC');</script>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-JN5VPPV3KC"></script>
`;

export async function onRequest(context) {
  const response = await context.next();
  const type = response.headers.get("content-type") || "";
  if ((response.status !== 200 && response.status !== 404) || !type.includes("text/html")) return response;
  return new HTMLRewriter()
    .on("head", { element(el) { el.append(GA_TAG, { html: true }); } })
    .transform(response);
}
