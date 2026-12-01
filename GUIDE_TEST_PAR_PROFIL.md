# 🧪 Guide de test par profil - CLAIMiDOC

## ✅ Statut système

**Les serveurs sont maintenant actifs :**
- 🔗 **Frontend** : http://localhost:3000
- 🔗 **Backend API** : http://localhost:8080
- 🔗 **Documentation API** : http://localhost:8080/docs
- 🗄️ **Qdrant** : Running (Docker)
- 📦 **Documents indexés** : 193 chunks

---

## 👤 Profil 1 : ASSURÉ (alice.assure)

### Connexion
- **URL** : http://localhost:3000/login
- **Identifiant** : `alice.assure`
- **Mot de passe** : `MotDePasseDemo2026`

### Ce que vous pouvez tester

#### 1. Page d'accueil (/assure)
- ✅ Vérifiez que vous voyez votre numéro de contrat (P-1001)
- ✅ Interface simplifiée sans accès administration

#### 2. Assistant documentaire
- Posez des questions sur votre contrat :
  - "Quelle est ma franchise ?"
  - "Quelles sont les exclusions de mon contrat ?"
  - "Comment déclarer un sinistre ?"
  - "Suis-je couvert pour le bris de glace ?"
- ✅ Vous devriez recevoir des réponses avec des **citations cliquables**
- ✅ Chaque citation affiche : article, page, extrait
- ✅ Cliquez sur une citation → le PDF s'ouvre à la bonne page

#### 3. Mes documents
- Accédez à la liste de vos documents
- ✅ Vous ne voyez que les documents **publics** (pas les documents internes)
- ✅ Cliquez pour ouvrir un PDF de contrat

#### 4. Mes sinistres
- Consultez votre historique de sinistres
- ✅ Vue en lecture seule
- ✅ Pas d'accès aux fonctions de gestion

#### 5. Ce que vous NE pouvez PAS faire
- ❌ Accéder à /dashboard ou /claims
- ❌ Voir les documents internes/restreints
- ❌ Approuver des demandes
- ❌ Accéder à l'administration

---

## 👨‍💼 Profil 2 : GESTIONNAIRE (gaspard.gestionnaire)

### Connexion
- **URL** : http://localhost:3000/login
- **Identifiant** : `gaspard.gestionnaire`
- **Mot de passe** : `MotDePasseDemo2026`

### Ce que vous pouvez tester

#### 1. Tableau de bord (/dashboard)
- ✅ Accès au tableau de bord complet
- ✅ Vue d'ensemble des dossiers en cours
- ✅ KPI et métriques

#### 2. Dossier D-42 (/claims/D-42)

**Interface à 3 panneaux :**

##### Panneau gauche : Pièces du dossier
- **Upload de photos** :
  - Glissez-déposez une image (JPEG, PNG, WebP)
  - ✅ Analyse automatique (zones endommagées, gravité)
  - ✅ Message de clarification si photo floue/insuffisante
  - Cliquez sur l'icône de zoom pour agrandir

##### Panneau central : Conversation + Instruction

**Partie haute - Assistant :**
- Posez des questions :
  - "Quelle est la franchise pour un bris de pare-chocs ?"
  - "Le remplacement de pare-chocs est-il couvert ?"
  - "Quel est le plafond d'indemnisation ?"
- ✅ Réponses sourcées avec citations
- ✅ Cliquez sur citation → PDF s'ouvre (panneau droit)

**Partie basse - Instruire le dossier :**

1. **Remplissez le formulaire** :
   - Contrat : `P-1001`
   - Date sinistre : `2026-05-01`
   - Nature : `Bris de pare-chocs` (menu déroulant)
   
2. **Facture JSON** (pré-remplie) :
   ```json
   {
     "number": "F-2026-0042",
     "date": "2026-05-02",
     "total_ttc": "556",
     "lines": [
       {
         "label": "Pare-chocs avant (remplacement)",
         "quantity": "1",
         "unit_price": "420",
         "total": "420"
       },
       {
         "label": "Main d'oeuvre (heure)",
         "quantity": "2",
         "unit_price": "68",
         "total": "136"
       }
     ]
   }
   ```

3. **Cliquez sur "Lancer l'analyse"** :
   - ⏳ Le système analyse...
   - ✅ **Cohérence** : vérifications (totaux, prix, dates, doublons)
   - ✅ **Score de risque** indicatif
   - ✅ **Brouillon** de demande avec calcul détaillé :
     - Montant éligible
     - Franchise déduite
     - Plafond applicable
     - Montant final proposé

4. **Approuver la demande** :
   - Cliquez sur "Approuver..."
   - ✅ Le **hash du contenu** s'affiche (8 premiers caractères)
   - Recopiez ces 8 caractères pour confirmer
   - ✅ Si montant ≤ 2 500 EUR : approbation OK
   - ❌ Si montant > 2 500 EUR : **escalade vers superviseur**

##### Panneau droit : Visionneuse PDF
- Affiche le PDF à la page citée
- Navigation page par page

#### 3. Évaluation (/eval)
- ✅ Accès aux métriques du système
- ✅ Résultats des 150 scénarios de test

#### 4. Ce que vous NE pouvez PAS faire
- ❌ Approuver des demandes > 2 500 EUR
- ❌ Accéder à /supervisor ou /admin
- ❌ Voir les documents "restreints" (réservés superviseur)

---

## 👩‍💼 Profil 3 : SUPERVISEUR (sonia.superviseur)

### Connexion
- **URL** : http://localhost:3000/login
- **Identifiant** : `sonia.superviseur`
- **Mot de passe** : `MotDePasseDemo2026`

### Ce que vous pouvez tester

#### 1. Espace superviseur (/supervisor)
- ✅ Vue d'ensemble de l'activité
- ✅ **KPI d'équipe** : dossiers en cours, taux d'escalade, temps moyen
- ✅ **File d'escalade** : dossiers nécessitant approbation > 2 500 EUR
- ✅ **Activité récente** : journal d'audit en temps réel

#### 2. Toutes les fonctions gestionnaire
- ✅ Accès complet à /dashboard et /claims/D-42
- ✅ Instruction de dossiers
- ✅ **Approbation SANS LIMITE de montant**

#### 3. Administration (/admin)
- **Gestion des utilisateurs** :
  - ✅ Liste de tous les utilisateurs
  - ✅ Modifier les rôles
  - ✅ Révoquer des sessions

- **Gestion des sessions** :
  - ✅ Voir toutes les sessions actives
  - ✅ Révoquer une session spécifique

- **Audit** :
  - ✅ Journal complet des actions
  - ✅ Filtrage par utilisateur/action

#### 4. Documents
- ✅ Accès à **TOUS** les documents :
  - Publics (contrats)
  - Internes (guides, procédures)
  - Restreints (documents confidentiels superviseur uniquement)

#### 5. Évaluation avancée
- ✅ Métriques détaillées
- ✅ Résultats par catégorie
- ✅ Tests de sécurité et d'accès

---

## 🧪 Scénarios de test recommandés

### Test 1 : Workflow complet (Gestionnaire)
1. Se connecter en tant que `gaspard.gestionnaire`
2. Aller sur /claims/D-42
3. Uploader 2-3 photos
4. Poser une question sur la franchise
5. Remplir le formulaire avec montant < 2 500 EUR
6. Lancer l'analyse
7. Vérifier la cohérence
8. Approuver avec le hash (8 caractères)
9. ✅ Vérifier que la demande est créée

### Test 2 : Escalade (Gestionnaire → Superviseur)
1. Se connecter en tant que `gaspard.gestionnaire`
2. Aller sur /claims/D-42
3. Modifier la facture pour un montant > 2 500 EUR :
   ```json
   {
     ...
     "total_ttc": "3500",
     "lines": [
       {"label": "Pare-chocs + phare", "quantity": "1", "unit_price": "2800", "total": "2800"},
       {"label": "Main d'oeuvre", "quantity": "10", "unit_price": "70", "total": "700"}
     ]
   }
   ```
4. Lancer l'analyse
5. ✅ Tenter d'approuver → **Erreur 403** (escalade requise)
6. Se déconnecter
7. Se connecter en tant que `sonia.superviseur`
8. Aller sur /supervisor → File d'escalade
9. ✅ Approuver la demande > 2 500 EUR

### Test 3 : Contrôle d'accès (Assuré)
1. Se connecter en tant que `alice.assure`
2. Tenter d'accéder à /claims/D-42
3. ✅ **Redirection automatique** ou 403 Forbidden
4. Tenter d'accéder à /admin
5. ✅ **Accès refusé**
6. Dans l'assistant, poser une question
7. ✅ Ne voir que les documents **publics** dans les citations

### Test 4 : Citations et PDF
1. N'importe quel profil connecté
2. Poser une question : "Quelle est la franchise ?"
3. ✅ Réponse avec plusieurs citations
4. Survoler une citation
5. ✅ Tooltip avec l'extrait exact
6. Cliquer sur une citation
7. ✅ Le PDF s'ouvre dans le panneau droit
8. ✅ Le PDF est à la bonne page

### Test 5 : Mode sombre / Palette de commandes
1. N'importe quel profil
2. Cliquer sur l'icône lune/soleil
3. ✅ Thème change instantanément
4. Appuyer sur **Ctrl+K** (ou Cmd+K sur Mac)
5. ✅ Palette de commandes s'ouvre
6. Taper "dashboard" ou "dossier"
7. ✅ Navigation rapide

---

## 🔍 Points à vérifier

### Sécurité
- [ ] Un assuré ne peut pas accéder aux dossiers
- [ ] Un gestionnaire ne peut pas approuver > 2 500 EUR
- [ ] Les documents internes/restreints sont filtrés selon le rôle
- [ ] La modification du brouillon invalide l'ancien hash d'approbation

### Workflow
- [ ] L'analyse détecte les incohérences (totaux, prix, dates)
- [ ] Le calcul de remboursement est correct : min(montant - franchise, plafond)
- [ ] L'approbation exige la confirmation avec le hash (8 caractères)
- [ ] Une demande approuvée génère un ID unique

### RAG (Assistant)
- [ ] Les réponses incluent des citations validées
- [ ] "Information non trouvée" quand hors corpus
- [ ] Les citations cliquables ouvrent le bon PDF à la bonne page
- [ ] Le reranking filtre les passages non pertinents

### UX
- [ ] Les 3 panneaux sont redimensionnables (desktop)
- [ ] Sur mobile : onglets Pièces / Assistant / Document
- [ ] Le thème clair/sombre persiste
- [ ] La palette Ctrl+K affiche les bonnes destinations selon le rôle

---

## 🐛 Si quelque chose ne fonctionne pas

### Authentification échoue
```bash
# Vérifier que les utilisateurs existent
cd backend
python scripts/seed_users.py
```

### Photos ne s'uploadent pas
- Mode VLM=stub : l'analyse retourne des données simulées
- Vérifier la console du navigateur (F12) pour les erreurs

### Citations vides ou "Information non trouvée"
- Vérifier que l'indexation s'est bien passée : 193 chunks
- Mode dégradé (EMBEDDER=hash, RERANKER=lexical) = qualité limitée

### Le PDF ne s'ouvre pas
- Vérifier la connexion Internet (worker pdf.js chargé depuis cdnjs)
- Vérifier que le document est accessible pour votre rôle

### Erreur 404 sur les routes API
- Vérifier que le backend tourne sur http://localhost:8080
- Vérifier `frontend/.env.local` : `FASTAPI_URL=http://localhost:8080`

---

## 📊 Données de démonstration

### Contrats disponibles
- **P-1001** : Contrat Tous Risques (alice.assure)
- Contrats Au Tiers
- Avenants, barèmes, exclusions

### Documents indexés
- 40 PDF synthétiques
- 193 chunks (articles + pages)
- 3 niveaux d'accès : public / interne / restreint

### Workflow demo
- Dossier : **D-42**
- Facture pré-remplie : 556 EUR TTC
- Franchise type : 150-200 EUR
- Plafond : 5 000 EUR

---

## 🎯 Pour aller plus loin

Une fois les tests de base validés :

1. **Testez avec les vrais modèles** (BGE-M3, Qwen2.5-VL) si vous avez le GPU
2. **Installez Tesseract** pour l'OCR des 6 documents scannés
3. **Lancez l'évaluation complète** : `cd backend && make eval`
4. **Testez le bot Telegram** (voir README section 9)
5. **Essayez Docker Compose** pour un déploiement complet

---

**Bon test ! 🚀**

Tous les serveurs sont opérationnels :
- Frontend : http://localhost:3000
- Backend : http://localhost:8080
- Documentation : http://localhost:8080/docs
