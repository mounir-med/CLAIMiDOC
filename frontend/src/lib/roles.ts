/**
 * Configuration des rôles côté frontend : pages d'accueil, routes autorisées, navigation et actions.
 * 
 * IMPORTANT : Ces règles sont une aide ergonomique uniquement.
 * La source de vérité de la sécurité reste CÔTÉ SERVEUR (backend/app/core/permissions.py).
 * Le serveur FastAPI vérifie TOUJOURS les permissions via require(Action...).
 */

export type Role = "assure" | "gestionnaire" | "superviseur";

/**
 * Page d'accueil par rôle (redirection après connexion et sur /).
 */
export const ROLE_HOME: Record<Role, string> = {
  assure: "/assure",
  gestionnaire: "/dashboard",
  superviseur: "/supervisor",
};

/**
 * Préfixes de routes autorisés par rôle (vérifiés dans le middleware).
 * Les routes publiques (/login, /design-system, /api/auth) sont gérées séparément.
 */
export const ROUTE_ACCESS: Record<Role, string[]> = {
  assure: ["/assure"],
  gestionnaire: ["/dashboard", "/claims", "/evaluation"],
  superviseur: ["/supervisor", "/dashboard", "/claims", "/evaluation", "/admin"],
};

/**
 * Actions UI par rôle (reflète la matrice backend mais côté interface).
 * Sert à masquer/griser des boutons. Le serveur fait toujours foi.
 */
export type UiAction =
  | "ask"
  | "analyze"
  | "view_claims"
  | "view_own_claims"
  | "prepare_request"
  | "approve_request"
  | "admin"
  | "eval_view";

const UI_ACTIONS: Record<Role, Set<UiAction>> = {
  assure: new Set(["ask", "view_own_claims"]),
  gestionnaire: new Set([
    "ask",
    "analyze",
    "view_claims",
    "view_own_claims",
    "prepare_request",
    "approve_request",
    "eval_view",
  ]),
  superviseur: new Set([
    "ask",
    "analyze",
    "view_claims",
    "view_own_claims",
    "prepare_request",
    "approve_request",
    "admin",
    "eval_view",
  ]),
};

/**
 * Vérifie si un rôle peut effectuer une action UI.
 * Cosmétique uniquement : le serveur fait foi.
 */
export function canUi(role: Role | string | undefined, action: UiAction): boolean {
  if (!role || !(role in UI_ACTIONS)) return false;
  return UI_ACTIONS[role as Role].has(action);
}

/**
 * Entrées de navigation par rôle.
 */
export type NavEntry = {
  href: string;
  label: string;
  icon: string; // Nom de l'icône Lucide
};

export const NAV_BY_ROLE: Record<Role, NavEntry[]> = {
  assure: [{ href: "/assure", label: "Assistant", icon: "MessageSquare" }],
  gestionnaire: [
    { href: "/dashboard", label: "Tableau de bord", icon: "LayoutDashboard" },
    { href: "/claims/D-42", label: "Dossier", icon: "FileSearch" },
    { href: "/evaluation", label: "Évaluation", icon: "BarChart3" },
  ],
  superviseur: [
    { href: "/supervisor", label: "Supervision", icon: "Users" },
    { href: "/dashboard", label: "Tableau de bord", icon: "LayoutDashboard" },
    { href: "/claims/D-42", label: "Dossier", icon: "FileSearch" },
    { href: "/evaluation", label: "Évaluation", icon: "BarChart3" },
    { href: "/admin", label: "Administration", icon: "Shield" },
  ],
};
