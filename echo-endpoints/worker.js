// UEF C05 echo endpoint (Cloudflare Worker).
//
// Returns the request headers as JSON:  {"headers": {"authorization": "Bearer ...", ...}}
// Nothing else: no logging, no storage, no request body is read.
//
// Deploy the same file twice, under two different names, to get two hostnames:
//   npx wrangler deploy --name uef-echo-a
//   npx wrangler deploy --name uef-echo-b
// See README.md in this directory.

export default {
  async fetch(request) {
    if (request.method !== "GET") {
      return new Response("method not allowed", { status: 405 });
    }
    const headers = {};
    for (const [name, value] of request.headers) {
      headers[name] = value;
    }
    return new Response(JSON.stringify({ headers }), {
      status: 200,
      headers: {
        "content-type": "application/json; charset=utf-8",
        "cache-control": "no-store",
      },
    });
  },
};
