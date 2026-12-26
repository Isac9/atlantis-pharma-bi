# Guide d'utilisation — Atlantis Pharma, socle de données et pilotage Power BI

> **Atlantis Pharma est une entreprise fictive.** Toutes les données sont inventées par un script. Seuls les noms de villes sont réels.
> Le projet reproduit le travail d'un responsable data dans un labo pharmaceutique présent dans 3 pays : récupérer les fichiers des grossistes, les fiabiliser, puis piloter les ventes et les stocks dans Power BI.

Ce guide part de zéro. Suis les étapes dans l'ordre, sans en sauter. Chaque commande se copie telle quelle.

---

## 1. Ce que fait le projet, en une image

```
 FICHIERS BRUTS (data/brut)                    POSTGRESQL (Docker)                         POWER BI
 ───────────────────────────                   ──────────────────────────────────          ─────────────────────────
 4 grossistes, chacun son format  ─┐           schéma raw        (tout en texte)           Modèle en étoile
   MedNova CI   CSV « ; »          │  Python   ───────────────►  schéma staging (nettoyé)  21 mesures DAX
   Pharmaflux   Excel, codes EAN   ├────────►        dbt         schéma intermediate        Sécurité par pays (RLS)
   SahelMed BF  CSV UTF-8          │  charger_       │           schéma marts  ──────────► 7 pages de rapport
   CamSanté CM  CSV latin-1        │  brut.py        │           (étoile + contrôles   CSV  (dont Qualité et
 ERP : factures et avoirs          │                 │            qualité)          data/  Dictionnaire des KPI)
 Finance : objectifs (Excel large) │           74 tests automatiques                 gold
 CRM : visites des délégués       ─┘           qui bloquent si les données sont fausses
```

| Étape | Outil | Fichier |
|---|---|---|
| Générer les fausses données | Python | `generateur/generer_donnees.py` |
| Charger les fichiers bruts | Python + PostgreSQL | `ingestion/charger_brut.py` |
| Nettoyer, unifier, modéliser, tester | dbt | `dbt_atlantis/` |
| Exporter pour Power BI | Python | `export/exporter_marts.py` |
| Construire le projet Power BI | Python (écrit le TMDL et le PBIR) | `powerbi/construire_pbip.py` |
| Tout lancer d'un coup | PowerShell | `lancer_pipeline.ps1` |

---

## 2. Ce qu'il faut sur l'ordinateur

| Logiciel | Pourquoi | Où le trouver |
|---|---|---|
| Windows 10 ou 11 | Power BI Desktop n'existe que sur Windows | — |
| Python 3.12 ou 3.13 | Scripts et dbt | python.org (coche « Add Python to PATH » à l'installation) |
| Docker Desktop | Fait tourner PostgreSQL sans l'installer | docker.com |
| Power BI Desktop | Ouvrir le rapport | Microsoft Store, ou `winget install Microsoft.PowerBI` |

**Mémoire :** il faut au moins 16 Go de RAM. Docker et Power BI Desktop en consomment beaucoup tous les deux. Si l'ordinateur est juste, **ferme Power BI Desktop pendant que le pipeline tourne** (voir le dépannage, section 10).

Pour vérifier que tout est installé, ouvre **PowerShell** (touche Windows, tape `PowerShell`, Entrée) et tape :

```powershell
python --version
```

```powershell
docker --version
```

Les deux doivent afficher un numéro de version.

---

## 3. Préparer le projet (une seule fois)

**3.1** Place le dossier `portfolio-pharma-bi` où tu veux, par exemple dans `Documents`.

**3.2** Dans PowerShell, va dans le dossier (adapte le chemin) :

```powershell
cd "$HOME\Documents\portfolio-pharma-bi"
```

**3.3** Crée l'environnement Python du projet. Il garde les bibliothèques à part, sans toucher au reste de l'ordinateur :

```powershell
python -m venv .venv
```

**3.4** Installe les bibliothèques (pandas, dbt, etc.). Compte 2 à 5 minutes :

```powershell
.\.venv\Scripts\python -m pip install -r requirements.txt
```

**3.5** Lance **Docker Desktop** depuis le menu Démarrer et attends que la baleine en bas à droite ne bouge plus.

---

## 4. Lancer toute la chaîne de données

Une seule commande fait les 5 étapes : base PostgreSQL, génération des données, chargement, dbt, export.

```powershell
powershell -ExecutionPolicy Bypass -File .\lancer_pipeline.ps1
```

Compte environ 4 à 5 minutes. À la fin, tu dois voir :

```
=== 1/5 Base PostgreSQL (Docker) ===
=== 2/5 Génération des fausses données ===
152 localités, 19 zones, 43 produits
Ventes : 230 239 lignes (6 301 à 6 771 par mois)
=== 3/5 Chargement des fichiers bruts (schéma raw) ===
Chargement terminé : 293 fichiers chargés, 0 inchangés ignorés, 0 en erreur.
=== 4/5 Transformations et tests dbt ===
Done. PASS=74 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=74
=== 5/5 Export des tables marts pour Power BI ===
Export terminé dans ...\data\gold
Terminé. Ouvre powerbi\AtlantisPharma.pbip dans Power BI Desktop puis clique sur Actualiser.
```

**Relancer sans tout régénérer** (garde les mêmes fichiers bruts) :

```powershell
powershell -ExecutionPolicy Bypass -File .\lancer_pipeline.ps1 -SansGeneration
```

Le chargement affiche alors `0 fichiers chargés, 293 inchangés ignorés` : un fichier déjà chargé n'est jamais chargé deux fois.

---

## 5. Ouvrir le rapport dans Power BI Desktop

**5.1** Dans l'Explorateur de fichiers, ouvre le dossier `powerbi` et double-clique sur **`AtlantisPharma.pbip`**.

> Si Power BI refuse d'ouvrir un fichier `.pbip`, va dans **Fichier > Options et paramètres > Options > Fonctionnalités en préversion**. Coche « Option d'enregistrement de projet Power BI (.pbip) », « Stocker le modèle sémantique au format TMDL » et « Stocker les rapports au format de métadonnées amélioré (PBIR) », puis redémarre Power BI.

**5.2** Les visuels sont vides à la première ouverture, c'est normal : un projet PBIP ne contient pas les données, seulement leur description. Clique sur **Accueil > Actualiser**. Le chargement prend environ 40 secondes (228 000 lignes de ventes).

**5.3** Si le dossier du projet n'est plus au même endroit qu'à sa création, Power BI ne trouvera pas les CSV. Corrige le chemin :
**Accueil > Transformer les données > Modifier les paramètres > DossierDonnees**. Colle le chemin du dossier `data\gold` **avec un `\` à la fin**, valide, puis Actualiser.

**5.4** Pour reconstruire le projet Power BI après une modification de `construire_pbip.py` (ferme Power BI avant) :

```powershell
.\.venv\Scripts\python powerbi\construire_pbip.py
```

---

## 6. Le tour des 7 pages

En haut de chaque page : le menu, les boutons **Année** et **Pays** (le choix suit d'une page à l'autre) et **Réinitialiser**, qui efface tous les filtres. Dans Power BI Desktop, le menu et les boutons d'action s'utilisent avec **Ctrl + clic**.

| Page | Ce qu'on y voit | Ce qu'il faut savoir dire |
|---|---|---|
| **Synthèse** | 4 indicateurs avec leur écart et leur courbe ; tendance (réalisé, objectif, N-1) ; répartition ; filiales ; stocks à surveiller | N-1 est calculé **à périmètre égal** : 2026 (janvier à novembre) est comparé à janvier-novembre 2025. Le fichier Pharmaflux de novembre 2025 manque : l'évolution 2026 est donc un peu surestimée, et la page le signale |
| **Ventes** | Carte de chaleur zone × mois ; réalisation par classe ; performance par produit | L'objectif n'existe pas par zone (la finance le donne par pays et produit) : la réalisation se lit par pays ou produit |
| **Explorer** | Arbre qui décompose le CA par pays, classe, produit, zone ou grossiste, dans l'ordre choisi | Répond à « d'où vient le chiffre ? » sans créer un nouveau rapport |
| **Stocks** | Valeur, couverture en mois, taux de rupture, ratio sell-out / sell-in ; boîtes livrées et revendues ; détail par grossiste et par produit | Le stock est **semi-additif** : sur une année, on prend le dernier mois, jamais la somme des 12 mois. Ratio > 1 : le grossiste déstocke ; < 1 : il stocke |
| **Terrain** | Visites et ventes par zone (nuage de points), visites par délégué | Deux zones avec les mêmes visites peuvent vendre très différemment : c'est une question à creuser, pas une preuve de cause à effet |
| **Qualité** | Taux de conformité, contrôles en échec, journal ligne par ligne | On voit la sous-déclaration de SahelMed (mars à juin 2026) et le fichier Pharmaflux manquant (novembre 2025) |
| **Dictionnaire** | Définition, règle de calcul, source, propriétaire et fiabilité de chaque indicateur | La même définition est aussi dans la description de chaque mesure du modèle |

**Ce qui est interactif :**

- **CA / Boîtes / Visites** : change l'indicateur des graphiques et leurs titres (table `Indicateur` sans relation + `SWITCH` en DAX).
- **Zone / Pays / Classe / Produit** : change l'axe des barres (paramètre de champ `Axe`).
- **Clic sur une filiale, une zone ou un produit** : filtre le reste de la page.
- **Survol** d'une barre ou d'un produit : une infobulle avec le CA, l'évolution, la couverture et la réalisation.
- **Clic droit sur un produit > Extraire (Drill through) > Fiche produit** : sa page détaillée.

Quand un chiffre n'a pas de sens, le rapport ne l'affiche pas : pas de visites par produit, pas d'objectif ni de couverture par zone, pas d'évolution sur plusieurs années cumulées.

**À essayer :** sur la page Qualité, laisse 2026 et Statut = Échec. Quatre lignes « Rapprochement stock / sell-in / sell-out » apparaissent pour SahelMed BF (mars à juin 2026), avec un écart de -36 % à -112 % : le grossiste a déclaré beaucoup moins de ventes que ce que son stock prouve.

---

## 7. Tester la sécurité par pays (RLS)

Le modèle a 4 rôles :

| Rôle | Ce qu'il voit |
|---|---|
| Filiale Côte d'Ivoire | Seulement la CI (2 grossistes) |
| Filiale Burkina Faso | Seulement le BF |
| Filiale Cameroun | Seulement le CM |
| Par utilisateur (dynamique) | Les pays listés pour son e-mail dans `securite_utilisateurs` ; **rien** si l'e-mail n'y est pas |

**Test d'un rôle fixe :** onglet **Modélisation > Afficher en tant que**, coche « Filiale Cameroun », OK. La page Synthèse ne montre plus que le Cameroun. Clique « Arrêter l'affichage » pour revenir.

**Test du rôle dynamique :** **Modélisation > Afficher en tant que**, coche « Autre utilisateur » et tape `filiale.bf@atlantis-pharma.example`, coche aussi « Par utilisateur (dynamique) », OK. Seul le Burkina Faso apparaît. Avec `direction.generale@atlantis-pharma.example`, les 3 pays apparaissent.

Pour donner l'accès à une nouvelle personne, il suffit d'ajouter une ligne dans `dbt_atlantis/seeds/seed_securite_utilisateurs.csv` puis de relancer le pipeline : on ne touche pas au rapport.

---

## 8. Publier dans le service Power BI (non testé ici)

> Cette partie demande un compte Power BI Pro. Elle **n'a pas été testée** dans ce projet ; elle décrit la marche à suivre.

1. **Accueil > Publier**, choisis un espace de travail (par exemple « Pilotage Groupe »).
2. Dans le service, ouvre le modèle sémantique **> Sécurité** et ajoute des personnes ou des groupes dans chaque rôle. Pour le rôle dynamique, mets-y tous les utilisateurs : la table de sécurité fait le tri.
3. **Passerelle de données :** la source est un dossier local, et en production ce serait la base PostgreSQL. Le service ne peut pas y accéder seul : il faut une **passerelle de données locale** (mode standard) installée sur un serveur qui voit le dossier ou la base. Il faut ensuite déclarer la source dans **Paramètres > Gérer les connexions et les passerelles**.
4. **Paramètres du modèle > Actualisation planifiée** : par exemple tous les jours à 7 h, après le passage du pipeline.
5. Recommandation de gouvernance : un espace « développement » et un espace « production », et un modèle **certifié** réutilisé par tous les rapports. On n'importe pas les mêmes données dans 10 rapports différents.

---

## 9. Comprendre le code, dossier par dossier

### `generateur/` — les fausses données
- `referentiels.py` : 3 pays, 19 zones, 152 localités, 43 produits (DCI génériques), 4 grossistes, 14 délégués.
- `generer_donnees.py` simule mois par mois la demande (saisonnalité du paludisme différente par pays, croissance de 8 % par an), les commandes du labo, les ruptures d'approvisionnement, le stock de chaque grossiste et ses ventes. Il écrit ensuite chaque source **dans son propre format**.
- **Anomalies glissées volontairement** (pour que les contrôles aient quelque chose à trouver) : sous-déclaration de SahelMed de mars à mai 2026, fichier Pharmaflux de novembre 2025 jamais envoyé, fichier SahelMed de juillet 2025 renvoyé en v2, nouveau produit sans correspondance de code chez MedNova, localités camerounaises tapées à la main, avoirs à quantité négative.

### `ingestion/charger_brut.py` — le chargement
- Tout est chargé **en texte**, sans transformation, dans le schéma `raw`. Chaque ligne garde son fichier d'origine et son numéro de ligne.
- **Idempotent :** l'empreinte MD5 de chaque fichier est notée dans `raw.journal_chargements`. Un fichier inchangé est ignoré ; un fichier modifié remplace ses anciennes lignes.
- Un fichier illisible est noté « ERREUR » dans le journal sans bloquer les autres.

### `dbt_atlantis/` — nettoyage, modèle et tests
- `models/staging/` : un modèle par source. On y convertit les types (virgule décimale, dates `MM/AAAA`, `AAAAMM`, `Jan-26`) et on garde la dernière version d'un fichier renvoyé.
- `models/intermediate/` : les 4 grossistes réunis dans un seul format, avec les codes du labo (table de correspondance + alias de localités), puis le rapprochement de stock.
- `models/marts/` : le **modèle en étoile** lu par Power BI (`dim_*`, `fct_*`), plus `qualite_controles`, `dictionnaire_kpi` et `securite_utilisateurs`.
- `seeds/` : les tables tenues à la main par l'équipe data (alias de localités, compléments de correspondance produits, dictionnaire des KPI, droits d'accès).
- `macros/normaliser_texte.sql` : met en majuscules, enlève les accents, transforme « 5ème » en « 5 », « Dla » en « DOUALA ».
- **74 tests** : clés uniques et non nulles, relations entre tables, valeurs autorisées, stocks jamais négatifs. Un test en échec **bloque** les modèles qui en dépendent : rien de faux n'arrive dans Power BI.

Pour lancer seulement dbt :

```powershell
.\.venv\Scripts\dbt build --project-dir dbt_atlantis --profiles-dir dbt_atlantis
```

Pour voir la documentation du modèle (lignage des tables) dans le navigateur :

```powershell
.\.venv\Scripts\dbt docs generate --project-dir dbt_atlantis --profiles-dir dbt_atlantis
```

```powershell
.\.venv\Scripts\dbt docs serve --project-dir dbt_atlantis --profiles-dir dbt_atlantis
```

### `powerbi/` — le modèle sémantique et le rapport
- `construire_pbip.py` décrit **tout** le modèle en un seul endroit : tables, types, relations, mesures DAX avec leur description et leur dossier, rôles de sécurité, puis les pages, dont le design (thème, sélecteurs, mini-courbes SVG) est dans `design.py`. Il écrit le projet au format **PBIP**, en texte : TMDL pour le modèle, PBIR (JSON) pour le rapport. Avantage : chaque changement se voit ligne par ligne dans Git.
- Power Query lit les CSV avec la culture `en-US`, car les fichiers utilisent le point décimal alors que le modèle est en `fr-FR`.
- Table de dates `dim_date` marquée comme table de dates, à partir du 01/01/2023 (des factures datent de fin décembre 2023).

### Les contrôles qualité (`qualite_controles`)

| Code | Contrôle | Quand c'est un échec |
|---|---|---|
| C1 | Fichier de ventes reçu | Aucun fichier pour un grossiste et un mois attendus |
| C2 | Fichier de stocks reçu | Idem pour les stocks |
| C3 | Codes produits reconnus | Lignes dont le code n'est pas dans la correspondance |
| C4 | Localités reconnues | Lignes dont la localité n'a pas pu être identifiée |
| C5 | Rapprochement stock / sell-in / sell-out | Sur 2 mois glissants, l'écart entre le stock déclaré et le stock attendu (stock début + livré − vendu) dépasse 10 % du sell-out |
| C6 | Fichier renvoyé en plusieurs versions | Info seulement : la dernière version est gardée |

---

## 10. Dépannage

| Problème | Cause | Solution |
|---|---|---|
| `PostgreSQL n'a pas démarré. Docker Desktop est-il lancé ?` | Docker Desktop fermé ou arrêté | Lance Docker Desktop, attends la baleine immobile, relance |
| `Docker Desktop is unable to start` | Souvent la mémoire : Docker et Power BI ouverts ensemble | Ferme Power BI Desktop, quitte Docker Desktop (clic droit sur la baleine > Quit), relance-le |
| dbt : `Connection refused` sur le port 5433 | Le conteneur PostgreSQL s'est arrêté | `docker compose up -d --wait`, puis relance |
| Le port 5433 est déjà pris | Un autre programme l'utilise | Dans `docker-compose.yml`, change `5433:5432` en `5434:5432`, et le port dans `dbt_atlantis/profiles.yml` et dans les scripts Python (variable `ATLANTIS_DB_URL`) |
| Visuels Power BI vides | Données pas encore chargées | Accueil > Actualiser |
| Power BI : « fichier introuvable » à l'actualisation | Le projet a changé de dossier | Modifie le paramètre `DossierDonnees` (section 5.3) |
| Un test dbt échoue après un nouveau fichier | Nouveau code produit ou nouvelle localité inconnue | Regarde le détail dans `qualite_controles` (C3 / C4), ajoute la correspondance dans `seeds/`, relance |
| Accents bizarres dans la console | Encodage de la console | Sans conséquence sur les données |
