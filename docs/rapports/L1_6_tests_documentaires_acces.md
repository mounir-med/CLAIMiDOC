# L1.6 — Rapport de tests documentaires et d'accès

Exécution : `cd backend && pytest -q` — **75 tests passés** (embedder `hash`, reranker lexical, Qdrant en mémoire, OCR Tesseract `eng`).

| Exigence de validation | Test | Résultat |
|---|---|---|
| « Quelle est la franchise en cas de bris de pare-chocs ? » → réponse sourcée (doc, page, article) | `test_bumper_deductible_is_sourced` | passé |
| Question hors corpus refusée explicitement | `test_out_of_corpus_is_refused` | passé |
| Un assuré / gestionnaire ne reçoit jamais de passage restreint | `test_restricted_never_leaks_to_assure_or_gestionnaire` | passé |
| Le superviseur peut lire le restreint | `test_superviseur_can_read_restricted` | passé |
| L'assuré n'obtient jamais d'interne | `test_assure_never_gets_internal` | passé |
| Seule la version en vigueur est citée | `test_only_current_version_is_used` | passé |
| Accès PDF : 404 identique inexistant/interdit | `test_document_endpoint_access` | passé |
| Limitation de débit (429) | `test_rate_limit` | passé |
| Révocation de session / rôles admin | `test_admin_requires_superviseur_and_session_revocation` | passé |
| Journal d'audit sans contenu | `test_audit_has_no_content` | passé |
| Pipeline : découpage article/page, OCR des scans | `test_chunking`, ingestion de 236 chunks dont 6 PDF scannés | passé |

**Limites** : ces tests utilisent un embedder de substitution ; la pertinence réelle de BGE-M3 n'est pas évaluée ici. Le seuil de refus hors corpus (`RERANK_MIN_SCORE`) doit être recalibré avec le reranker réel. L'OCR de test n'a que le pack anglais (accents dégradés).
