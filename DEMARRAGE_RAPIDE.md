# Guide de démarrage rapide - CLAIMiDOC

## ✅ État actuel du système

Les serveurs sont démarrés et opérationnels :
- **Backend (API FastAPI)** : http://localhost:8000
- **Frontend (Interface web)** : http://localhost:3001 ⚠️
- **Qdrant (Base vectorielle)** : Docker container en cours d'exécution
- **Documents indexés** : 193 chunks (sans OCR)

## 🔐 Connexion

Ouvrez http://localhost:3001 dans votre navigateur et connectez-vous avec l'un des comptes suivants :

### Comptes de démonstration

| Identifiant | Mot de passe | Rôle | Accès |
|-------------|--------------|------|-------|
| `gaspard.gestionnaire` | `MotDePasseDemo2026` | Gestionnaire | Instruction des dossiers, approbation ≤ 2 500 EUR |
| `alice.assure` | `MotDePasseDemo2026` | Assuré | Consultation documents publics |
| `sonia.superviseur` | `MotDePasseDemo2026` | Superviseur | Administration, approbation sans limite |

## 🚀 Utilisation

### Pour tester la page des dossiers (Claims)

1. Connectez-vous avec `gaspard.gestionnaire` / `MotDePasseDemo2026`
2. Accédez à : http://localhost:3001/claims/D-42
3. Vous pouvez maintenant :
   - **Uploader des photos** (glisser-déposer dans la zone de gauche)
   - **Poser des questions** dans le panneau de conversation
   - **Lancer une analyse** en remplissant le formulaire du dossier

### Tester l'assistant documentaire

1. Dans la conversation, posez une question comme :
   - "Quelle est la franchise en cas de bris de pare-chocs ?"
   - "Quelles sont les exclusions du contrat ?"
2. Les réponses incluront des citations cliquables avec les références (article, page)

## 🔧 Corrections appliquées

### 1. SessionProvider manquant
**Problème** : `useSession must be wrapped in a <SessionProvider />`  
**Solution** : Ajout de `<SessionProvider>` dans `frontend/src/components/layout/providers.tsx`

### 2. Documents non indexés
**Problème** : Qdrant vide, aucune réponse possible  
**Solution** : Exécution de l'ingestion avec `--no-ocr` (193 chunks indexés)

### 3. Erreur "Unexpected token '<', '<!DOCTYPE'..."
**Cause** : Requêtes non authentifiées retournant du HTML au lieu de JSON  
**Solution** : Avec le SessionProvider corrigé, l'authentification fonctionne correctement

## 📝 Commandes utiles

### Redémarrer les serveurs

Si les serveurs s'arrêtent, utilisez ces commandes dans Kiro :

```bash
# Backend
cd backend
uvicorn app.main:app --port 8000 --reload

# Frontend (dans un autre terminal)
cd frontend
npm run dev
```

### Réindexer les documents

```bash
cd backend
python -m app.ingestion.run_ingestion --corpus ../data/corpus --embedder hash --no-ocr --recreate
```

### Vérifier l'état de Qdrant

```bash
docker ps --filter "name=qdrant"
```

Si Qdrant est arrêté :

```bash
docker start qdrant
```

## ⚠️ Points importants

1. **Port frontend modifié** : Le frontend utilise maintenant le port **3001** (pas 3000) car le port 3000 était déjà occupé

2. **OCR désactivé** : L'indexation a été faite sans OCR (Tesseract non installé). Les 6 documents scannés du corpus ne sont pas totalement exploitables. Pour activer l'OCR :
   - Installer Tesseract : https://github.com/tesseract-ocr/tesseract
   - Réindexer avec `--embedder hash` (sans `--no-ocr`)

3. **Mode dégradé** : Le système utilise actuellement :
   - `EMBEDDER=hash` (substitut, pas BGE-M3)
   - `RERANKER=lexical` (substitut, pas le cross-encoder)
   - `LLM_MODE=stub` (réponses simulées)
   - `VLM_MODE=stub` (analyse photo simulée)
   
   Les réponses sont donc de qualité limitée mais la **plomberie complète fonctionne** (sécurité, workflow, citations, approbation).

4. **Docker Desktop** : Doit rester actif pour Qdrant

## 🐛 Dépannage

### "Port 3000 is in use"
Le frontend utilise automatiquement le port 3001. Utilisez http://localhost:3001

### "Connection refused" sur Qdrant
```bash
docker start qdrant
```

### Les serveurs se sont arrêtés
Vérifiez avec `docker ps` pour Qdrant et relancez les serveurs backend/frontend

### Erreur d'authentification après connexion
1. Videz le cache du navigateur
2. Utilisez la navigation privée
3. Vérifiez que vous utilisez http://localhost:3001 (pas 3000)

## 📚 Documentation complète

Voir `README.md` pour :
- Architecture complète
- Configuration des vrais modèles (BGE-M3, Qwen2.5-VL)
- Tests et évaluation
- Déploiement Docker Compose

## 🎯 Prochaines étapes

Pour passer en mode production ou avec les vrais modèles :

1. **Installer Tesseract** pour l'OCR des documents scannés
2. **Configurer les modèles réels** dans `backend/.env` :
   - `EMBEDDER=bge-m3`
   - `RERANKER=cross-encoder`
   - `LLM_MODE=openai` + configurer vLLM ou Ollama
   - `VLM_MODE=openai` + serveur vLLM avec Qwen2.5-VL
3. **Réindexer avec BGE-M3** (avec `--recreate`)
4. **Recalibrer `RERANK_MIN_SCORE`** selon le vrai reranker

---

**Système prêt !** Ouvrez http://localhost:3001 et connectez-vous.
