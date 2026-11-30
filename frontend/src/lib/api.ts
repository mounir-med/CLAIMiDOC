/** Client navigateur : n'appelle QUE les route handlers Next.js (/api/proxy/*). Aucune clé, aucun jeton côté navigateur. */
export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`/api/proxy/${path.replace(/^\//, "")}`, { ...init, headers: { ...(init?.body && !(init.body instanceof FormData) ? { "Content-Type": "application/json" } : {}), ...init?.headers } });
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = (await res.json()).detail ?? detail; } catch { /* corps non JSON */ }
    throw new ApiError(res.status, humanError(res.status, String(detail)));
  }
  return res.json() as Promise<T>;
}

export function humanError(status: number, detail: string): string {
  if (status === 403) return `Action non autorisée : ${detail}`; // 403 renvoyé par le serveur, affiché tel quel
  if (status === 401) return "Votre session a expiré. Reconnectez-vous.";
  if (status === 409) return `Conflit : ${detail}`;
  if (status === 429) return "Trop de requêtes : patientez une minute.";
  return detail || "Une erreur est survenue. Réessayez.";
}
