# Lance toute la chaîne Atlantis Pharma, de la génération des données à l'export pour Power BI.
# Usage (depuis le dossier du projet) :  powershell -ExecutionPolicy Bypass -File .\lancer_pipeline.ps1
#   -SansGeneration : ne régénère pas les fausses données (garde data\brut tel quel)
param([switch]$SansGeneration)
$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"
Set-Location $PSScriptRoot
$py = ".\.venv\Scripts\python.exe"
$dbt = ".\.venv\Scripts\dbt.exe"

function Etape($titre) { Write-Host "`n=== $titre ===" -ForegroundColor Cyan }

Etape "1/5 Base PostgreSQL (Docker)"
docker compose up -d --wait
if ($LASTEXITCODE -ne 0) { throw "PostgreSQL n'a pas démarré. Docker Desktop est-il lancé ?" }

if (-not $SansGeneration) {
    Etape "2/5 Génération des fausses données"
    & $py generateur\generer_donnees.py
    if ($LASTEXITCODE -ne 0) { throw "Échec de la génération" }
} else { Etape "2/5 Génération ignorée (-SansGeneration)" }

Etape "3/5 Chargement des fichiers bruts (schéma raw)"
& $py ingestion\charger_brut.py
if ($LASTEXITCODE -ne 0) { throw "Des fichiers n'ont pas pu être chargés : voir raw.journal_chargements" }

Etape "4/5 Transformations et tests dbt"
& $dbt build --project-dir dbt_atlantis --profiles-dir dbt_atlantis
if ($LASTEXITCODE -ne 0) { throw "dbt a trouvé une erreur : rien n'est exporté vers Power BI" }

Etape "5/5 Export des tables marts pour Power BI"
& $py export\exporter_marts.py
if ($LASTEXITCODE -ne 0) { throw "Échec de l'export" }

Write-Host "`nTerminé. Ouvre powerbi\AtlantisPharma.pbip dans Power BI Desktop puis clique sur Actualiser." -ForegroundColor Green
