# Adaptation du reranker
`make dataset` (génère + vérifie 954 exemples, split par document) → `make train` (CrossEncoder + MLflow, **non exécuté dans la livraison**) → `python training/reranker/evaluate_reranker.py ...` (nDCG@5 / MRR@10, 3 configurations). Exemples « vérifiés par construction » : relire un échantillon humain avant conclusions.
