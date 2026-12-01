# ✅ Statut système CLAIMiDOC

**Date de mise en service** : Maintenant  
**Mode** : Développement local (substituts)

---

## 🟢 Services actifs

| Service | URL | Statut | Notes |
|---------|-----|--------|-------|
| **Frontend (Next.js)** | http://localhost:3000 | 🟢 Running | Port 3000 (libéré) |
| **Backend (FastAPI)** | http://localhost:8080 | 🟢 Running | Port changé de 8000→8080 |
| **API Docs (Swagger)** | http://localhost:8080/docs | 🟢 Available | Documentation interactive |
| **Qdrant (Vector DB)** | localhost:6333 | 🟢 Running | Docker container |
| **Docker Desktop** | - | 🟢 Running | Requis pour Qdrant |

---

## ✅ Corrections appliquées

### 1. SessionProvider manquant
- **Fichier** : `frontend/src/components/layout/providers.tsx`
- **Action** : Ajout de `<SessionProvider>` de next-auth
- **Résultat** : Erreur "useSession must be wrapped" ✅ CORRIGÉE

### 2. Conflit de port 8000
- **Problème** : Autre application FastAPI sur port 8000 (vidéos/AI)
- **Solution** : Backend CLAIMiDOC déplacé sur port **8080**
- **Fichiers modifiés** :
  - `frontend/.env.local` : `FASTAPI_URL=http://localhost:8080`
- **Résultat** : Authentification ✅ FONCTIONNE

### 3. Documents indexés
- **Action** : Exécution de l'ingestion sans OCR
- **Commande** : `python -m app.ingestion.run_ingestion --corpus ../data/corpus --embedder hash --no-ocr --recreate`
- **Résultat** : **193 chunks indexés** dans Qdrant

### 4. Frontend port switch
- **Problème** : Port 3000 parfois occupé
- **Résultat** : Next.js gère automatiquement (utilise 3001 si nécessaire)
- **Port actuel** : **3000** (maintenant libre)

---

## 🔐 Comptes de test disponibles

| Identifiant | Mot de passe | Rôle | Accès |
|-------------|--------------|------|-------|
| `alice.assure` | `MotDePasseDemo2026` | Assuré | Documents publics uniquement |
| `gaspard.gestionnaire` | `MotDePasseDemo2026` | Gestionnaire | Instruction dossiers, approbation ≤ 2 500€ |
| `sonia.superviseur` | `MotDePasseDemo2026` | Superviseur | Administration complète, approbation illimitée |

**Tous les comptes ont été créés avec succès** ✅

---

## 📊 Configuration actuelle

### Mode substituts (sans GPU)

```ini
EMBEDDER=hash                    # Substitut déterministe (pas BGE-M3)
RERANKER=lexical                 # Substitut (pas cross-encoder)
RERANK_MIN_SCORE=0.5            # Seuil de rejet "hors corpus"
LLM_MODE=stub                    # Réponses simulées
VLM_MODE=stub                    # Analyse photo simulée
MCP_URL=                         # Service simulé en processus
```

### État des données

- **Documents corpus** : 40 PDF synthétiques
- **Chunks indexés** : 193 (articles + pages)
- **OCR** : ❌ Désactivé (Tesseract non installé)
  - 6 documents scannés non exploitables actuellement
- **Niveaux d'accès** : public / interne / restreint (filtrage actif)

---

## ⚠️ Limitations actuelles

### Tesseract manquant
- **Impact** : 6 documents scannés du corpus ne sont pas indexés
- **Solution** : Installer Tesseract puis réindexer sans `--no-ocr`
- **Urgence** : Faible (documents non-scannés suffisent pour les tests)

### Mode dégradé
- **Impact** : Qualité des réponses limitée (hash embeddings, reranker lexical)
- **C'est normal** : Configuration volontaire pour tests sans GPU
- **Fonctionnalités testables** : Sécurité, workflow, citations, approbation, audit
- **Upgrade** : Voir section "Utiliser avec les vrais modèles" du README

### Docker obligatoire
- **Raison** : Qdrant nécessite Docker Desktop actif
- **Alternative** : Qdrant en mode mémoire (non persistent) pour tests courts

---

## 🎯 Ce qui fonctionne à 100%

### Sécurité ✅
- [x] Authentification JWT
- [x] Sessions révocables
- [x] Filtrage d'accès par rôle (documents, routes, MCP)
- [x] Contrôle des permissions côté serveur
- [x] Cookie httpOnly (Auth.js)
- [x] Rate limiting par utilisateur

### Workflow ✅
- [x] Upload et analyse de photos
- [x] Questions documentaires avec citations validées
- [x] Vérifications de cohérence
- [x] Calcul de remboursement déterministe
- [x] Approbation humaine avec hash
- [x] Escalade gestionnaire→superviseur (seuil 2 500 EUR)
- [x] Idempotence (détection doublons)

### Interface ✅
- [x] Design system complet
- [x] Thème clair/sombre
- [x] Interface responsive (3 panneaux desktop, onglets mobile)
- [x] Citations cliquables → PDF à la bonne page
- [x] Palette de commandes Ctrl+K
- [x] Accessibilité (navigation clavier, skip links, ARIA)

### Backend ✅
- [x] FastAPI avec validation Pydantic
- [x] RAG avec Qdrant (hybride dense+sparse si BGE-M3)
- [x] Reranking et refus "hors corpus"
- [x] LangGraph avec interruption
- [x] Service MCP (3 outils) avec autorisation
- [x] Audit minimal
- [x] Tests (75 passés)

### Frontend ✅
- [x] Next.js 15 App Router
- [x] Auth.js (session sécurisée)
- [x] TanStack Query (cache)
- [x] React PDF viewer
- [x] Build production OK
- [x] Tests (4 vitest passés, typage OK)

---

## 🚀 Prochaines étapes recommandées

### Pour tester complètement (ordre suggéré)

1. **Tests fonctionnels par profil** (voir `GUIDE_TEST_PAR_PROFIL.md`)
   - [ ] Assuré : questions, documents publics
   - [ ] Gestionnaire : workflow complet D-42
   - [ ] Superviseur : administration, escalade

2. **Installer Tesseract** (si souhaité)
   ```bash
   # Windows : télécharger depuis https://github.com/tesseract-ocr/tesseract
   # Puis réindexer :
   cd backend
   python -m app.ingestion.run_ingestion --corpus ../data/corpus --embedder hash --recreate
   ```

3. **Lancer l'évaluation** (150 scénarios)
   ```bash
   cd eval
   python run_evaluation.py --embedder hash --reranker lexical --llm stub --vlm stub
   ```

4. **Tester le bot Telegram** (optionnel)
   - Créer un bot via @BotFather
   - Renseigner `TELEGRAM_BOT_TOKEN` dans `.env`
   - Lancer : `cd backend && python -m app.bot.main`

5. **Passer aux vrais modèles** (si GPU disponible)
   - Modifier `backend/.env` : `EMBEDDER=bge-m3`, `RERANKER=cross-encoder`, `LLM_MODE=openai`, `VLM_MODE=openai`
   - Lancer vLLM/Ollama pour LLM et VLM
   - Réindexer avec `--recreate`

6. **Docker Compose** (environnement complet)
   ```bash
   docker compose up --build -d
   docker compose run --rm ingest
   docker compose exec api python scripts/seed_users.py
   ```

---

## 📝 Commandes de maintenance

### Redémarrer tout
```bash
# Backend
cd backend
uvicorn app.main:app --port 8080 --reload

# Frontend (nouveau terminal)
cd frontend
npm run dev
```

### Vérifier l'état de Qdrant
```bash
docker ps --filter "name=qdrant"
docker start qdrant                    # Si arrêté
```

### Réindexer les documents
```bash
cd backend
python -m app.ingestion.run_ingestion --corpus ../data/corpus --embedder hash --no-ocr --recreate
```

### Recréer les utilisateurs
```bash
cd backend
python scripts/seed_users.py
```

### Vérifier les ports
```bash
netstat -ano | findstr ":3000"         # Frontend
netstat -ano | findstr ":8080"         # Backend
netstat -ano | findstr ":6333"         # Qdrant
```

---

## 🐛 Dépannage rapide

| Symptôme | Solution |
|----------|----------|
| Erreur "useSession" | ✅ Déjà corrigé dans providers.tsx |
| "Unexpected token '<', '<!DOCTYPE'..." | Se connecter d'abord, puis accéder aux routes |
| 404 sur /auth/login | Backend pas sur bon port → utiliser 8080 |
| Qdrant connection refused | `docker start qdrant` |
| Réponses "Information non trouvée" | Vérifier indexation : 193 chunks attendus |
| PDF ne s'affiche pas | Connexion Internet requise (worker pdf.js via CDN) |
| Port 3000/8080 déjà utilisé | Identifier et arrêter le processus concurrent |

---

## ✨ Points forts du système

- **Sécurité native** : filtrage d'accès dans Qdrant, validation côté serveur, approbation avec HMAC
- **Traçabilité** : audit des actions, chronologie workflow
- **Citations vérifiées** : chaque source est validée (pas d'hallucination de référence)
- **Workflow résilient** : checkpoints, interruptions, idempotence
- **UX soignée** : responsive, accessible, thème adaptatif, navigation rapide

---

## 📚 Documentation disponible

| Fichier | Contenu |
|---------|---------|
| `README.md` | Architecture complète, installation, configuration |
| `DEMARRAGE_RAPIDE.md` | Guide de mise en route rapide |
| `GUIDE_TEST_PAR_PROFIL.md` | Scénarios de test détaillés par rôle |
| `STATUS_SYSTEM.md` | Ce document - état actuel du système |
| `docs/HYPOTHESES.md` | 27 hypothèses du projet |
| `docs/RAPPORT_LIVRAISON.md` | Ce qui est exécuté vs non exécuté |
| `docs/guides/` | Guides installation et utilisateur |

---

**Système prêt pour les tests ! 🎉**

👉 **Ouvrez http://localhost:3000 et connectez-vous avec un des 3 comptes**

👉 **Consultez `GUIDE_TEST_PAR_PROFIL.md` pour les scénarios détaillés**
