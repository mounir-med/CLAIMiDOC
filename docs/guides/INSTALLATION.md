# Guide d'installation

## Prérequis
Docker + Docker Compose ; (dev) Python 3.11+, Node 20 + pnpm, Tesseract (`tesseract-ocr`, `tesseract-ocr-fra`). GPU conseillé pour BGE-M3 / Qwen2.5-VL (sinon mode de secours API).

## 1. Configuration
```bash
cp .env.example .env
# générer des secrets forts :  python -c "import secrets;print(secrets.token_urlsafe(48))"
# renseigner : JWT_SECRET, APPROVAL_SECRET, BOT_API_KEY, DEMO_USERS_PASSWORD, POSTGRES_PASSWORD,
#              MINIO_ACCESS_KEY, MINIO_SECRET_KEY, AUTH_SECRET (+ TELEGRAM_BOT_TOKEN pour le bot)
```
## 2. Lancement
```bash
docker compose up --build -d
docker compose run --rm ingest                         # indexe le corpus dans Qdrant (EMBEDDER=bge-m3 : image avec extra [ml] requise)
docker compose exec api python scripts/seed_users.py   # comptes de démonstration
```
Web : http://localhost:3000 · API : http://localhost:8000/docs · MLflow : http://localhost:5000 · MinIO : :9001.
Le serveur MCP n'est volontairement **pas** publié sur l'hôte.

### Sans GPU / sans modèles (essai rapide)
`EMBEDDER=hash RERANKER=lexical RERANK_MIN_SCORE=0.5 LLM_MODE=stub VLM_MODE=stub` — qualité **dégradée** (voir rapport), utile pour valider la plomberie.
### Modèles réels
`pip install -e "backend[ml]"` ; `EMBEDDER=bge-m3`, `RERANKER=cross-encoder`, `LLM_MODE=openai` (Ollama/vLLM/API), `VLM_MODE=openai` avec vLLM : `vllm serve Qwen/Qwen2.5-VL-7B-Instruct` (quantification 4 bits possible).
**Recalibrer `RERANK_MIN_SCORE`** (refus hors corpus) avec le vrai reranker avant toute utilisation.

## 3. Tests
`make test` (pytest + vitest) · `make eval` (150 scénarios hors-ligne) · `cd frontend && pnpm e2e` (Playwright, serveur lancé).
## 4. Telegram
Application web → obtenir un code (`POST /telegram/link-code`) → dans Telegram : `/start <code>`.
## 5. Avant toute mise en production
Générer les lockfiles (`uv lock`, `pnpm install`), HTTPS devant Next.js/API, rotation des secrets, rate limiting partagé (Redis) si plusieurs workers, Alembic (`alembic upgrade head`) à la place de `create_all`, revue de sécurité indépendante.
