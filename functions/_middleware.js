// Password on *.pages.dev (production alias and branch previews), so only the real domain gets indexed.
// The password is the Pages secret PREVIEW_PASSWORD (repo is public). Any username works.
export async function onRequest({ request, env, next }) {
  if (!new URL(request.url).hostname.endsWith(".pages.dev")) return next();
  const [scheme, encoded] = (request.headers.get("Authorization") || "").split(" ");
  if (env.PREVIEW_PASSWORD && scheme === "Basic" && encoded) {
    const decoded = atob(encoded);
    if (decoded.slice(decoded.indexOf(":") + 1) === env.PREVIEW_PASSWORD) return next();
  }
  return new Response("Náhled je chráněný heslem.", {
    status: 401,
    headers: {
      "WWW-Authenticate": 'Basic realm="nahled", charset="UTF-8"',
      "Content-Type": "text/plain; charset=utf-8",
      "X-Robots-Tag": "noindex",
    },
  });
}
