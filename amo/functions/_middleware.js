// Injects the GA4 tag into every HTML page at the edge.
const GA_TAG = `
<script>
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
gtag('js',new Date());gtag('config','G-JN5VPPV3KC');
(function(){var d=false;function go(){if(d)return;d=true;var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=G-JN5VPPV3KC';document.head.appendChild(s);}
['scroll','mousemove','touchstart','keydown','pointerdown'].forEach(function(e){window.addEventListener(e,go,{once:true,passive:true});});
setTimeout(go,3500);})();
</script>
`;

export async function onRequest(context) {
  const response = await context.next();
  const type = response.headers.get("content-type") || "";
  if (response.status !== 200 || !type.includes("text/html")) return response;
  return new HTMLRewriter()
    .on("head", { element(el) { el.append(GA_TAG, { html: true }); } })
    .transform(response);
}
