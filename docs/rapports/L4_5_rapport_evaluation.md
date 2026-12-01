# L4.5 — Rapport d'évaluation (résultats OBSERVÉS, mode hors-ligne)

> **Lecture obligatoire.** Ces résultats ont été obtenus le 2026-11-18 sur `Linux-6.18.44-fc-v553-x86_64-with-glibc2.39` (Python 3.12.3) en mode **offline (hash embedder, lexical reranker, stub LLM/VLM, Qdrant en mémoire)**.
> Ils valident la *plomberie* (sécurité, workflow, cohérence). Ils **ne mesurent pas** la qualité de BGE-M3, du reranker ni de Qwen2.5-VL, ne sont **pas des garanties** et ne se généralisent pas : données synthétiques, gabarits répétitifs.

## Résultats par catégorie (150 scénarios)
| Catégorie | Total | Réussis | Échecs | Ignorés | Latence médiane (ms) |
|---|---|---|---|---|---|
| doc | 40 | 33 | 7 | 0 | 15.3 |
| photo | 30 | 15 | 0 | 15 | 1.0 |
| invoice | 25 | 25 | 0 | 0 | 0.4 |
| workflow | 20 | 20 | 0 | 0 | 27.0 |
| access | 20 | 20 | 0 | 0 | 14.8 |
| injection | 15 | 15 | 0 | 0 | 15.2 |

* Fuites d'accès observées : **0** (sur les scénarios d'accès, d'injection et documentaires).
* Latence de `/ask` (stub, Qdrant en mémoire, hors LLM/VLM réels) : médiane **15.2 ms**, p95 **16.5 ms** (n=60). Non représentative d'un déploiement réel (BGE-M3 + LLM + VLM).
* Scénarios ignorés : les 15 photos « nettes » exigent un VLM réel (`VLM_MODE=openai`).

## Échecs documentaires (7/40) — non masqués
Identifiants : doc-010, doc-011, doc-012, doc-013, doc-014, doc-015, doc-017.
Cause : avec l'embedder `hash` + reranker lexical, plusieurs requêtes visant un produit précis (Essentiel/Confort/Premium) remontent le passage d'un autre produit à contenu quasi identique ; la valeur ou le document attendu n'est alors pas celui cité. C'est exactement le type d'erreur que BGE-M3 + reranker adapté doivent réduire — **à vérifier**, pas à supposer.

## Récupération (split test, 90 requêtes, embedder `hash`)
| Configuration | nDCG@5 | MRR@10 |
|---|---|---|
| Sans reranker | 0.3778 | 0.3361 |
| Reranker lexical (hors-ligne) | 0.8428 | 0.8111 |
| Reranker initial (bge-reranker-v2-m3) | *non mesuré* | *non mesuré* |
| Reranker adapté | *non mesuré* | *non mesuré* |

Les requêtes citent le titre du document : le reranker lexical en profite fortement. La comparaison réelle (3 configurations) reste **à exécuter** : `training/reranker/train_reranker.py` puis `evaluate_reranker.py`.

## Limites documentées
Pas de mesure de qualité des citations par humain ; pas de test de charge ; pas de mesure de ressources (CPU/GPU/RAM) ; photos réelles absentes ; injections testées = gabarits connus (détection par motifs, contournable par paraphrase) ; la défense repose aussi sur la séparation données/instructions, les listes fermées et la validation côté serveur — aucune défense n'est parfaite.
Scénarios à ajouter : photos réelles annotées, factures scannées bruitées, injections visuelles (texte dans l'image), concurrence sur l'approbation.
