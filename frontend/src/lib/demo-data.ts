/** DONNÉES DE DÉMONSTRATION (synthétiques) pour le tableau de bord : aucun endpoint d'agrégation n'existe encore côté API. */
export type ClaimRow = { id: string; policy: string; label: string; status: "en_cours" | "a_verifier" | "valide" | "anomalie"; amount: number; date: string };
export const demoClaims: ClaimRow[] = [
  { id: "D-42", policy: "P-1001", label: "Bris de pare-chocs", status: "a_verifier", amount: 556, date: "2026-05-02" },
  { id: "D-43", policy: "P-1002", label: "Collision", status: "en_cours", amount: 2100, date: "2026-05-06" },
  { id: "D-44", policy: "P-1003", label: "Bris de glace", status: "valide", amount: 320, date: "2026-05-09" },
  { id: "D-45", policy: "P-1004", label: "Bris de pare-chocs", status: "anomalie", amount: 870, date: "2026-05-11" },
  { id: "D-46", policy: "P-1006", label: "Collision", status: "en_cours", amount: 1250, date: "2026-05-14" },
];
export const demoStats = { enCours: 12, tempsMoyenJours: 6.4, tauxEscalade: 0.18 };
