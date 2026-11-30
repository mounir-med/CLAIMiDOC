import { getToken } from "next-auth/jwt";
import { NextRequest } from "next/server";

const FASTAPI = process.env.FASTAPI_URL ?? "http://localhost:8000";
// Liste blanche des préfixes exposés au navigateur : tout le reste est refusé ici (les permissions réelles restent côté FastAPI).
const ALLOWED = ["ask", "documents", "claims", "policies", "workflow", "admin", "auth/me", "telegram/link-code", "me", "eval"];

async function handler(req: NextRequest, { params }: { params: Promise<{ path: string[] }> }) {
  const { path } = await params;
  const target = path.join("/");
  
  if (!ALLOWED.some((p) => target === p || target.startsWith(`${p}/`))) {
    return Response.json({ detail: "Route non exposée" }, { status: 404 });
  }
  
  const secure = req.nextUrl.protocol === "https:" || req.headers.get("x-forwarded-proto") === "https";
  const token = await getToken({ req, secret: process.env.AUTH_SECRET, secureCookie: secure, salt: secure ? "__Secure-authjs.session-token" : "authjs.session-token" });
  
  if (!token?.accessToken) {
    return Response.json({ detail: "Non authentifié" }, { status: 401 });
  }
  
  const headers = new Headers();
  headers.set("Authorization", `Bearer ${token.accessToken}`);
  const ct = req.headers.get("content-type");
  if (ct) headers.set("content-type", ct);
  const hasBody = !["GET", "HEAD"].includes(req.method);
  
  const upstream = await fetch(`${FASTAPI}/${target}${req.nextUrl.search}`, { method: req.method, headers, body: hasBody ? await req.arrayBuffer() : undefined, cache: "no-store" });
  
  // statut (dont 403) et corps du serveur renvoyés tels quels ; flux SSE préservé
  return new Response(upstream.body, { status: upstream.status, headers: { "content-type": upstream.headers.get("content-type") ?? "application/json", "cache-control": "no-store" } });
}
export { handler as GET, handler as POST, handler as PATCH };
