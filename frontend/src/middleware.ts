import { auth } from "@/auth";
import { ROLE_HOME, ROUTE_ACCESS, type Role } from "@/lib/roles";

export default auth((req) => {
  const path = req.nextUrl.pathname;
  const open = path.startsWith("/login") || path.startsWith("/design-system") || path.startsWith("/api");

  // Routes publiques et API
  if (open) return;

  // Authentification requise
  if (!req.auth) return Response.redirect(new URL("/login", req.nextUrl));

  const role = req.auth.user?.role as Role | undefined;

  // Rôle absent ou inconnu : déconnexion
  if (!role || !(role in ROLE_HOME)) {
    return Response.redirect(new URL("/login", req.nextUrl));
  }

  // Accès à la racine : redirection vers la page d'accueil du rôle
  if (path === "/") {
    return Response.redirect(new URL(ROLE_HOME[role], req.nextUrl));
  }

  // Vérification des routes autorisées
  const allowedPrefixes = ROUTE_ACCESS[role];
  const hasAccess = allowedPrefixes.some((prefix) => path === prefix || path.startsWith(`${prefix}/`));

  if (!hasAccess) {
    // Redirection vers la page d'accueil du rôle (pas de fuite d'information)
    return Response.redirect(new URL(ROLE_HOME[role], req.nextUrl));
  }
});

export const config = { matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"] };
