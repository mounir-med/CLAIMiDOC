# 🧪 Test du workflow complet - CLAIMiDOC

## Objectif
Valider le workflow d'instruction d'un dossier de sinistre de bout en bout.

---

## 📋 Pré-requis

- ✅ Serveurs lancés (frontend:3000, backend:8080, Qdrant)
- ✅ Utilisateurs créés
- ✅ Documents indexés (193 chunks)

---

## 🎯 Test 1: Workflow standard (Gestionnaire < 2 500 EUR)

### Étape 1: Connexion
1. Ouvrir http://localhost:3000/login
2. Se connecter avec:
   - **Identifiant**: `gaspard.gestionnaire`
   - **Mot de passe**: `MotDePasseDemo2026`
3. ✅ Vérifier: Redirection vers `/dashboard`

### Étape 2: Accès au dossier D-42
1. Naviguer vers http://localhost:3000/claims/D-42
2. ✅ Vérifier: La page s'affiche avec 3 panneaux
   - Gauche: Pièces du dossier
   - Centre: Conversation + Instruction
   - Droite: Visionneuse PDF (vide au départ)

### Étape 3: Upload de photos (Optionnel)
1. Dans le panneau gauche, **glisser-déposer** une image (JPG/PNG)
2. ✅ Vérifier: 
   - L'image s'affiche
   - Analyse automatique démarre (en mode stub: résultats simulés)
   - Résultat d'analyse visible sous la photo

**Note**: En mode VLM=stub, l'analyse retourne des données simulées. C'est normal.

### Étape 4: Questions à l'assistant
Dans le panneau central (partie conversation), poser:
1. **Question 1**: "Quelle est la franchise pour un bris de pare-chocs ?"
   - ✅ Vérifier: Réponse avec citation (article, page)
   - ✅ Cliquer sur la citation → PDF s'ouvre dans le panneau droit

2. **Question 2**: "Quel est le plafond d'indemnisation ?"
   - ✅ Vérifier: Réponse sourcée

### Étape 5: Remplir le formulaire
Dans le panneau central (partie basse), remplir:

**Champs**:
- **Contrat**: `P-1001`
- **Date sinistre**: `2026-05-01` (ou date actuelle)
- **Nature**: Sélectionner `Bris de pare-chocs` dans le menu déroulant

**Facture JSON** (pré-remplie, vous pouvez modifier):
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

### Étape 6: Lancer l'analyse
1. **Cliquer** sur le bouton "⏵ Lancer l'analyse"
2. ⏳ Attendre quelques secondes
3. ✅ Vérifier l'affichage de:

#### Section "Cohérence"
Doit afficher plusieurs vérifications:
- ✅ **Totaux vérifiés et cohérents** (420 + 136 = 556)
- ✅ **Prix dans le référentiel** (pare-chocs ~400-450 EUR: OK)
- ✅ **Dates cohérentes** (facture après sinistre)
- ✅ **Pas de doublon détecté**

**Score de risque**: Entre 0.0 et 1.0 (valeur indicative)

#### Section "Brouillon"
Doit afficher le calcul détaillé:

**Exemple attendu** (valeurs approximatives):
```
📄 Brouillon de demande de remboursement

Contrat: P-1001
Dossier: D-42
Nature: Bris de pare-chocs

💰 Calcul:
Montant éligible:    556.00 EUR
Franchise appliquée: 150.00 EUR  (selon contrat)
Plafond applicable:  5000.00 EUR
─────────────────────────────────
Remboursement:       406.00 EUR

Hash du contenu: a1b2c3d4
```

**Formule de vérification**:
```
remboursement = min(556 - 150, 5000) = 406 EUR
```

#### Section "Chronologie"
Timeline du workflow:
- 🔵 Validation
- 🔵 Analyse
- 🔵 Cohérence
- 🔵 Brouillon généré
- ⏸️ **En attente d'approbation**

### Étape 7: Approuver la demande
1. **Cliquer** sur le bouton "Approuver..."
2. Une modale s'ouvre avec:
   - Résumé de la demande
   - **Hash du contenu** (8 premiers caractères, ex: `a1b2c3d4`)
   - Champ de confirmation

3. **Recopier** les 8 caractères du hash dans le champ
4. **Cliquer** sur "Confirmer l'approbation"

### Étape 8: Vérification finale
✅ **Succès attendu**:
- Toast de notification: "✅ Demande créée : RR-XXXX-YYYY"
- Statut change: "created"
- Timeline complète
- Le brouillon devient lecture seule

❌ **Si erreur**:
- 403: Montant > 2 500 EUR → Escalade superviseur requise
- 409: Hash invalide → Le brouillon a été modifié
- 422: Confirmation manquante

---

## 🎯 Test 2: Escalade superviseur (> 2 500 EUR)

### Étape 1: Modifier la facture
Toujours connecté en tant que `gaspard.gestionnaire`, modifier le JSON:

```json
{
  "number": "F-2026-0043",
  "date": "2026-05-02",
  "total_ttc": "3500",
  "lines": [
    {
      "label": "Pare-chocs + phare avant",
      "quantity": "1",
      "unit_price": "2800",
      "total": "2800"
    },
    {
      "label": "Main d'oeuvre (10 heures)",
      "quantity": "10",
      "unit_price": "70",
      "total": "700"
    }
  ]
}
```

### Étape 2: Lancer l'analyse
1. Cliquer "Lancer l'analyse"
2. Vérifier le calcul:
   ```
   Montant éligible: 3500 EUR
   - Franchise: 150 EUR
   = 3350 EUR (> seuil de 2 500 EUR)
   ```

### Étape 3: Tenter d'approuver
1. Cliquer "Approuver..."
2. Recopier le hash
3. Confirmer

### Étape 4: Vérification
❌ **Erreur attendue**: 
```
403 Forbidden
"Escalade requise : montant supérieur au seuil gestionnaire (2 500 EUR)"
```

✅ **C'est normal** : Seul un superviseur peut approuver.

### Étape 5: Approuver en tant que superviseur
1. **Se déconnecter**
2. **Se reconnecter** avec:
   - **Identifiant**: `sonia.superviseur`
   - **Mot de passe**: `MotDePasseDemo2026`
3. Accéder à `/supervisor` → File d'escalade
4. OU directement créer un nouveau workflow sur `/claims/D-42`
5. Lancer l'analyse avec le montant > 2 500 EUR
6. **Approuver** → ✅ **Succès** (superviseur n'a pas de limite)

---

## 🎯 Test 3: Modification du brouillon (invalidation hash)

### Objectif
Vérifier que modifier le brouillon invalide l'ancien hash d'approbation.

### Étapes
1. Lancer une analyse (formulaire standard)
2. Noter le **hash** affiché (ex: `a1b2c3d4`)
3. **Modifier** le résumé du brouillon (ex: changer un montant ou un texte)
4. Le hash devrait **changer automatiquement**
5. Tenter d'approuver avec l'**ancien hash**

### Résultat attendu
❌ **Erreur 409**: 
```
"Le brouillon a été modifié. Hash actuel différent de celui fourni."
```

✅ **Solution**: Utiliser le nouveau hash affiché

---

## 🎯 Test 4: Citations et PDF

### Étape 1: Poser une question
Dans le panneau conversation:
```
"Quelle est la franchise en cas de bris de pare-chocs ?"
```

### Étape 2: Vérifier la réponse
✅ Doit contenir:
- Texte de réponse
- Au moins une citation avec badge:
  - Nom du document (ex: `CG-TR-CONFORT`)
  - Version (ex: `p.2`)
  - Article (ex: `art. 6`)

### Étape 3: Interaction avec la citation
1. **Survoler** le badge de citation
   - ✅ Tooltip s'affiche avec l'extrait exact
2. **Cliquer** sur le badge
   - ✅ Le PDF s'ouvre dans le panneau de droite
   - ✅ Le PDF est à la bonne page (ex: page 2)
   - ✅ L'article mentionné est visible

### Étape 4: Navigation PDF
1. Utiliser les boutons ◀️ ▶️ pour changer de page
2. ✅ La navigation fonctionne
3. Poser une autre question avec citation différente
4. Cliquer sur la nouvelle citation
5. ✅ Le PDF change de page automatiquement

---

## 🎯 Test 5: Contrôle d'accès (Assuré)

### Objectif
Vérifier qu'un assuré ne peut pas accéder aux dossiers.

### Étapes
1. **Se déconnecter**
2. **Se reconnecter** avec `alice.assure` / `MotDePasseDemo2026`
3. Tenter d'accéder à http://localhost:3000/claims/D-42

### Résultat attendu
❌ **Accès refusé**: 
- Redirection automatique vers `/assure` (page d'accueil assuré)
- OU page 403 Forbidden

✅ **L'assuré reste sur sa page** avec seulement:
- Assistant documentaire
- Documents publics
- Historique sinistres (lecture seule)

---

## 🎯 Test 6: Thème et palette de commandes

### Thème clair/sombre
1. Cliquer sur l'icône **☀️/🌙** dans le menu latéral
2. ✅ Le thème change instantanément
3. ✅ Le choix persiste après rechargement de page

### Palette de commandes
1. Appuyer sur **Ctrl+K** (ou Cmd+K sur Mac)
2. ✅ La palette s'ouvre
3. Taper "dashboard" ou "dossier"
4. ✅ Suggestions filtrées selon votre rôle
5. Sélectionner une destination
6. ✅ Navigation instantanée

---

## 📊 Résultats attendus - Checklist

### Authentification ✅
- [ ] Login assuré fonctionne
- [ ] Login gestionnaire fonctionne
- [ ] Login superviseur fonctionne
- [ ] Déconnexion fonctionne
- [ ] Session persiste après F5

### RAG (Questions/Réponses) ✅
- [ ] Questions retournent des réponses
- [ ] Citations sont présentes et sourcées
- [ ] Citations sont cliquables
- [ ] PDF s'ouvre à la bonne page
- [ ] Tooltip fonctionne sur survol

### Workflow (Gestionnaire) ✅
- [ ] Upload photo fonctionne
- [ ] Formulaire accepte les données
- [ ] "Lancer l'analyse" fonctionne
- [ ] Vérifications de cohérence s'affichent
- [ ] Calcul de remboursement correct
- [ ] Hash d'approbation s'affiche
- [ ] Approbation avec hash fonctionne (< 2 500 EUR)
- [ ] Escalade fonctionne (> 2 500 EUR : erreur 403)

### Workflow (Superviseur) ✅
- [ ] Approuve sans limite de montant
- [ ] Accès à l'administration
- [ ] File d'escalade visible

### Sécurité ✅
- [ ] Assuré ne peut pas accéder aux claims
- [ ] Gestionnaire ne peut pas accéder à /admin
- [ ] Documents filtrés par niveau d'accès
- [ ] Modification brouillon invalide l'ancien hash

### UI/UX ✅
- [ ] 3 panneaux redimensionnables (desktop)
- [ ] Onglets sur mobile
- [ ] Thème clair/sombre fonctionne
- [ ] Palette Ctrl+K fonctionne
- [ ] Responsive (testez en redimensionnant)

---

## 🐛 Si un test échoue

### Problème: "Non authentifié" dans les requêtes API
**Solution**: Vérifier que le middleware exclut `/api`
```typescript
// frontend/src/middleware.ts
const open = path.startsWith("/login") || path.startsWith("/api");
```

### Problème: Workflow ne se lance pas
**Solutions**:
1. Vérifier que le backend tourne sur port 8080
2. Vérifier `FASTAPI_URL=http://localhost:8080` dans `.env.local`
3. Regarder la console (F12) pour les erreurs

### Problème: Hash d'approbation ne fonctionne pas
**Vérifications**:
1. Recopier exactement les 8 caractères affichés
2. Ne pas modifier le brouillon après avoir vu le hash
3. Vérifier que `APPROVAL_SECRET` est identique backend et serveur MCP

### Problème: PDF ne s'affiche pas
**Solutions**:
1. Vérifier la connexion Internet (worker pdf.js chargé depuis CDN)
2. Vérifier que les CSS react-pdf sont importés dans `layout.tsx`
3. Vérifier que le document est accessible pour votre rôle

---

## 📸 Captures recommandées

Pour valider le test, prenez des captures d'écran de:
1. ✅ Page assuré avec contrat P-1001 visible
2. ✅ Réponse avec citation cliquable
3. ✅ Section cohérence avec toutes les vérifications
4. ✅ Brouillon avec calcul détaillé et hash
5. ✅ Message de succès après approbation
6. ✅ Erreur 403 pour escalade (montant > 2 500 EUR)

---

**Bon test ! 🚀**

Tous les scénarios devraient fonctionner avec les corrections appliquées.
