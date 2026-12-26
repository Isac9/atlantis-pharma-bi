# Atlantis Pharma : socle de données et pilotage Power BI de 3 filiales

Projet personnel de Data & BI : consolider les ventes, les stocks, les objectifs et l'activité terrain d'un laboratoire présent en Côte d'Ivoire, au Burkina Faso et au Cameroun, puis les piloter dans Power BI.

> L'entreprise est fictive et les données sont générées par le projet (`generateur/`), avec des anomalies réalistes à détecter.

![Page Synthèse du rapport Power BI](docs/images/synthese.png)

![Page Explorer : décomposition du CA](docs/images/explorer.png)

## Architecture

```mermaid
flowchart LR
  A["Fichiers bruts<br/>4 grossistes, ERP, finance, CRM"] --> B["Python<br/>chargement idempotent"]
  B --> C[("PostgreSQL<br/>schéma raw")]
  C --> D["dbt<br/>staging, intermediate, marts"]
  D --> E["Power BI<br/>modèle en étoile, DAX, RLS"]
```

## Contenu

- **Intégration :** chaque grossiste a son format de fichier, ses codes produits et ses libellés de localités ; ils sont ramenés à un référentiel commun.
- **Qualité :** 74 tests dbt et 6 contrôles métier, dont le rapprochement stock / livraisons / ventes qui repère les sous-déclarations d'un grossiste.
- **Power BI (format PBIP) :** 7 pages, modèle en étoile, 21 mesures DAX (N-1 à périmètre égal, cumul annuel, couverture de stock), dictionnaire des KPI.
- **Rapport interactif :** thème sombre sur mesure, choix de l'indicateur et de l'axe d'analyse, arbre de décomposition, infobulles, fiche produit par clic droit ; visuels natifs uniquement.
- **Sécurité :** RLS par filiale et rôle dynamique par utilisateur.

## Lancer le projet

Prérequis : Windows, Python, Docker Desktop, Power BI Desktop.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File .\lancer_pipeline.ps1
```

Ouvrir ensuite `powerbi\AtlantisPharma.pbip`, régler le paramètre `DossierDonnees` sur le chemin complet du dossier `data\gold\` (avec `\` à la fin), puis cliquer sur **Actualiser**.

Guide complet : [docs/GUIDE_UTILISATION.md](docs/GUIDE_UTILISATION.md)
