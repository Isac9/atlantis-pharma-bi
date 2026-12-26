"""Charge les fichiers bruts (data/brut) tels quels dans le schéma `raw` de PostgreSQL.

Principes :
  - aucune transformation métier ici : toutes les colonnes sont chargées en texte, le nettoyage se fait dans dbt ;
  - chaque ligne garde sa trace : nom du fichier, numéro de ligne, date de chargement ;
  - idempotent : un fichier déjà chargé avec le même contenu (empreinte MD5) est ignoré ; si son contenu a changé,
    ses anciennes lignes sont supprimées puis rechargées. On peut donc relancer le script autant de fois qu'on veut ;
  - un journal (raw.journal_chargements) garde l'historique de chaque fichier traité.

Usage : python ingestion/charger_brut.py
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.types import Text

RACINE = Path(__file__).resolve().parent.parent
BRUT = RACINE / "data" / "brut"
URL = os.environ.get(
    "ATLANTIS_DB_URL",
    f"postgresql+psycopg://atlantis:{os.environ.get('POSTGRES_PASSWORD', 'atlantis_local')}@localhost:5433/atlantis",
)


def periode_du_nom(nom: str) -> str:
    """Extrait AAAA-MM du nom de fichier (formats AAAAMM ou AAAA-MM)."""
    m = re.search(r"(20\d{2})-?(\d{2})", nom)
    return f"{m.group(1)}-{m.group(2)}" if m else ""


def csv(sep=",", encoding="utf-8"):
    return lambda p: pd.read_csv(p, sep=sep, encoding=encoding, dtype=str, keep_default_na=False)


def excel(onglet, ligne_entete=0):
    return lambda p: pd.read_excel(p, sheet_name=onglet, header=ligne_entete, dtype=str).fillna("")


def objectifs(p: Path) -> pd.DataFrame:
    """Le fichier finance est au format large (un mois par colonne) : on le remet en format long."""
    large = pd.read_excel(p, sheet_name="Objectifs", header=2, dtype=str).fillna("")
    return large.melt(id_vars=["Pays", "Code produit"], var_name="mois_libelle", value_name="objectif")


@dataclass
class Source:
    table: str
    motif: str
    lecteur: Callable[[Path], pd.DataFrame]


SOURCES = [
    Source("ref_produits", "referentiels/produits.csv", csv()),
    Source("ref_localites", "referentiels/localites.csv", csv()),
    Source("ref_grossistes", "referentiels/grossistes.csv", csv()),
    Source("ref_pays", "referentiels/pays.csv", csv()),
    Source("ref_correspondance_produits", "referentiels/correspondance_produits.csv", csv()),
    Source("ref_delegues", "referentiels/delegues.csv", csv()),
    Source("mednova_ventes", "grossistes/mednova_ci/ventes_*.csv", csv(sep=";")),
    Source("mednova_stocks", "grossistes/mednova_ci/stocks_*.csv", csv(sep=";")),
    Source("pharmaflux_ventes", "grossistes/pharmaflux_ci/*.xlsx", excel("Ventes")),
    Source("pharmaflux_stocks", "grossistes/pharmaflux_ci/*.xlsx", excel("Stocks")),
    Source("sahelmed_ventes", "grossistes/sahelmed_bf/ventes_*.csv", csv(encoding="utf-8-sig")),
    Source("sahelmed_stocks", "grossistes/sahelmed_bf/stocks_*.csv", csv(encoding="utf-8-sig")),
    Source("camsante_ventes", "grossistes/camsante_cm/sales_*.csv", csv(encoding="latin-1")),
    Source("camsante_stocks", "grossistes/camsante_cm/stock_*.csv", csv(encoding="latin-1")),
    Source("erp_factures", "erp/export_factures_*.csv", csv(sep=";")),
    Source("finance_objectifs", "finance/objectifs_*.xlsx", objectifs),
    Source("crm_visites", "crm/visites_terrain.csv", csv()),
]


def nom_colonne(c: str) -> str:
    """'Stock fin de mois' -> 'stock_fin_de_mois', 'Désignation' -> 'designation'."""
    import unicodedata
    c = "".join(x for x in unicodedata.normalize("NFD", c) if unicodedata.category(x) != "Mn")
    return re.sub(r"[^a-z0-9]+", "_", c.strip().lower()).strip("_")


def empreinte(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def main() -> int:
    moteur = create_engine(URL)
    with moteur.begin() as cx:
        cx.execute(text("create schema if not exists raw"))
        cx.execute(text("""
            create table if not exists raw.journal_chargements (
                fichier text, table_cible text, empreinte_md5 text, nb_lignes int,
                charge_le timestamp, statut text, message text,
                primary key (fichier, table_cible))"""))
        deja = {(r[0], r[1]): r[2] for r in cx.execute(
            text("select fichier, table_cible, empreinte_md5 from raw.journal_chargements where statut = 'OK'"))}

    total, ignores, erreurs = 0, 0, 0
    for src in SOURCES:
        fichiers = sorted(BRUT.glob(src.motif))
        if not fichiers:
            print(f"[ATTENTION] aucun fichier pour {src.table} ({src.motif})")
        for f in fichiers:
            rel = f.relative_to(BRUT).as_posix()
            h = empreinte(f)
            if deja.get((rel, src.table)) == h:
                ignores += 1
                continue
            maintenant = datetime.now()
            try:
                df = src.lecteur(f)
                df.columns = [nom_colonne(c) for c in df.columns]
                df["_fichier"] = rel
                df["_periode_fichier"] = periode_du_nom(f.name)
                df["_ligne"] = (df.index + 2).astype(str)        # +2 : ligne d'en-tête et numérotation à partir de 1
                df["_charge_le"] = maintenant.isoformat(timespec="seconds")
                with moteur.begin() as cx:
                    existe = cx.execute(text("select to_regclass(:t)"), {"t": f"raw.{src.table}"}).scalar()
                    if existe:
                        cx.execute(text(f'delete from raw."{src.table}" where _fichier = :f'), {"f": rel})
                    df.to_sql(src.table, cx, schema="raw", if_exists="append", index=False,
                              dtype={c: Text() for c in df.columns}, method="multi", chunksize=2000)
                    cx.execute(text("""
                        insert into raw.journal_chargements values (:f, :t, :h, :n, :d, 'OK', null)
                        on conflict (fichier, table_cible) do update
                        set empreinte_md5 = excluded.empreinte_md5, nb_lignes = excluded.nb_lignes,
                            charge_le = excluded.charge_le, statut = 'OK', message = null"""),
                               {"f": rel, "t": src.table, "h": h, "n": len(df), "d": maintenant})
                total += 1
            except Exception as e:  # un fichier illisible ne doit pas bloquer les autres
                erreurs += 1
                print(f"[ERREUR] {rel} -> {src.table} : {e}")
                with moteur.begin() as cx:
                    cx.execute(text("""
                        insert into raw.journal_chargements values (:f, :t, :h, 0, :d, 'ERREUR', :m)
                        on conflict (fichier, table_cible) do update
                        set statut = 'ERREUR', message = excluded.message, charge_le = excluded.charge_le"""),
                               {"f": rel, "t": src.table, "h": h, "d": maintenant, "m": str(e)[:500]})
    print(f"Chargement terminé : {total} fichiers chargés, {ignores} inchangés ignorés, {erreurs} en erreur.")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
