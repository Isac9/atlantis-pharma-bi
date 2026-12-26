"""Exporte les tables du schéma `marts` en CSV (data/gold) : c'est la source lue par Power BI.

Format : UTF-8, séparateur virgule, point décimal, dates AAAA-MM-JJ -> lisible sans ambiguïté par Power Query.
Usage : python export/exporter_marts.py
"""
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "data" / "gold"
URL = os.environ.get(
    "ATLANTIS_DB_URL",
    f"postgresql+psycopg://atlantis:{os.environ.get('POSTGRES_PASSWORD', 'atlantis_local')}@localhost:5433/atlantis",
)

moteur = create_engine(URL)
SORTIE.mkdir(parents=True, exist_ok=True)
with moteur.connect() as cx:
    tables = [r[0] for r in cx.execute(text(
        "select table_name from information_schema.tables where table_schema = 'marts' order by 1"))]
    for t in tables:
        df = pd.read_sql(text(f'select * from marts."{t}"'), cx)
        df.to_csv(SORTIE / f"{t}.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
        print(f"{t:28s} {len(df):>8,d} lignes".replace(",", " "))
print(f"Export terminé dans {SORTIE}")
