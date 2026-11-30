/** Résultats OBSERVÉS par `make eval` (mode hors-ligne : embedder hash, reranker lexical, LLM/VLM stub, données synthétiques).
 *  Ne mesurent PAS la qualité de BGE-M3 / Qwen2.5-VL et ne sont pas des garanties. À régénérer sur votre machine. */
export const evalObserved = {
  mode: "hors-ligne (stub)",
  categories: [
    { name: "Documentaire", total: 40, passed: 33, skipped: 0 },
    { name: "Photos", total: 30, passed: 15, skipped: 15 },
    { name: "Factures", total: 25, passed: 25, skipped: 0 },
    { name: "Workflow", total: 20, passed: 20, skipped: 0 },
    { name: "Accès", total: 20, passed: 20, skipped: 0 },
    { name: "Injection", total: 15, passed: 15, skipped: 0 },
  ],
  latency: { medianMs: 15.4, p95Ms: 23.5 },
  retrieval: [
    { config: "Sans reranker", ndcg5: 0.378, mrr10: 0.336 },
    { config: "Lexical (hors-ligne)", ndcg5: 0.843, mrr10: 0.811 },
  ],
};
