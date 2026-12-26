"""Génère les fausses données brutes d'Atlantis Pharma (entreprise fictive), de janvier 2024 à novembre 2026.

Chaque source a son propre format, comme dans la vraie vie :
  - 4 grossistes envoient chaque mois leurs ventes (sell-out) et leurs stocks, chacun à sa façon ;
  - l'ERP du labo exporte les factures aux grossistes (sell-in) ;
  - la finance envoie les objectifs dans un Excel au format large (un mois par colonne) ;
  - le CRM terrain exporte les visites des délégués médicaux.

Des anomalies réalistes sont injectées volontairement (voir ANOMALIES en bas du fichier) pour que les
contrôles qualité aient quelque chose à trouver.

Usage : python generateur/generer_donnees.py   (écrit dans data/brut/, efface l'ancien contenu)
"""
from __future__ import annotations

import shutil
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

from referentiels import (DATE_LANCEMENT_NOUVEAU, DELEGUES, GROSSISTES, PAYS, POIDS_ZONE,
                          PRODUIT_NOUVEAU, PRODUITS, ZONES)

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "data" / "brut"
GRAINE = 2026
MOIS = pd.period_range("2024-01", "2026-11", freq="M")
MARGE_GROSSISTE = 1.12          # le grossiste revend au prix labo + 12 %
CROISSANCE_ANNUELLE = 0.08

rng = np.random.default_rng(GRAINE)


# ----------------------------------------------------------------------------------------------
# Référentiels
# ----------------------------------------------------------------------------------------------
def construire_localites() -> pd.DataFrame:
    lignes, n = [], {p[0]: 0 for p in PAYS}
    for code_zone, (pays, nom_zone, villes) in ZONES.items():
        for ville in villes:
            n[pays] += 1
            lignes.append({
                "code_localite": f"L{pays}{n[pays]:03d}",
                "nom_localite": ville,
                "code_zone": code_zone,
                "nom_zone": nom_zone,
                "code_pays": pays,
                "poids": POIDS_ZONE[code_zone] * rng.uniform(0.6, 1.4),
            })
    return pd.DataFrame(lignes)


def construire_produits() -> pd.DataFrame:
    cols = ["code_produit", "libelle_produit", "classe_therapeutique", "prix_cession_ht", "popularite", "saisonnier"]
    df = pd.DataFrame(PRODUITS + [PRODUIT_NOUVEAU], columns=cols)
    df["date_lancement"] = "2023-01-01"
    df.loc[df.code_produit == PRODUIT_NOUVEAU[0], "date_lancement"] = DATE_LANCEMENT_NOUVEAU + "-01"
    # Codes externes : EAN pour Pharmaflux, code interne pour MedNova
    df["ean13"] = [f"61{rng.integers(10**10, 10**11 - 1)}" for _ in range(len(df))]
    df["code_mednova"] = [f"MN-{c}" for c in rng.choice(np.arange(1000, 9999), size=len(df), replace=False)]
    return df


def saisonnalite(saisonnier: bool, pays: str, mois: int) -> float:
    """Pic du paludisme en saison des pluies, différent selon le pays."""
    if not saisonnier:
        return 1.0 + 0.05 * np.sin(2 * np.pi * mois / 12)
    pics = {"CI": {6: 1.35, 7: 1.5, 8: 1.45, 9: 1.4, 10: 1.25, 1: 0.8, 2: 0.8, 3: 0.85},
            "BF": {7: 1.5, 8: 1.8, 9: 1.85, 10: 1.6, 2: 0.65, 3: 0.6, 4: 0.7},
            "CM": {4: 1.2, 5: 1.3, 6: 1.35, 7: 1.35, 8: 1.3, 9: 1.25, 10: 1.15, 12: 0.85, 1: 0.8}}
    return pics[pays].get(mois, 1.0)


# ----------------------------------------------------------------------------------------------
# Simulation : demande, stocks, réapprovisionnement, ventes
# ----------------------------------------------------------------------------------------------
# Ruptures d'approvisionnement côté labo : (code produit, grossistes concernés, mois)
RUPTURES_LABO = [
    ("ATL-009", ["G01", "G02", "G03", "G04"], ["2025-04", "2025-05"]),
    ("ATL-021", ["G04"], ["2026-01", "2026-02"]),
    ("ATL-002", ["G03"], ["2025-09", "2025-10"]),
    ("ATL-030", ["G02"], ["2024-11", "2024-12"]),
    ("ATL-014", ["G01", "G02"], ["2026-08", "2026-09"]),
]


def simuler(localites: pd.DataFrame, produits: pd.DataFrame):
    zone_pays = {z: v[0] for z, v in ZONES.items()}
    # 1) Lignes potentielles grossiste x produit x localité avec une demande de base
    lignes = []
    for g_code, _, pays, zones, _ in GROSSISTES:
        locs = localites[localites.code_zone.isin(zones)]
        for _, loc in locs.iterrows():
            # Dans les zones couvertes par 2 grossistes (Abidjan, Centre), chacun a sa part de marché
            nb = sum(loc.code_zone in g[3] for g in GROSSISTES)
            part = 1.0 if nb == 1 else (rng.uniform(0.45, 0.65) if g_code == "G01" else None)
            if part is None:
                part = 1.0 - lignes_part.get(loc.code_localite, 0.5)
            if g_code == "G01" and nb > 1:
                lignes_part[loc.code_localite] = part
            for _, p in produits.iterrows():
                if rng.random() < 0.18:      # produit pas référencé chez ce grossiste pour cette localité
                    continue
                lignes.append((g_code, p.code_produit, loc.code_localite, pays,
                               12 * loc.poids * p.popularite * part, p.saisonnier, p.date_lancement))
    L = pd.DataFrame(lignes, columns=["g", "p", "loc", "pays", "base", "sais", "lancement"])
    L["lancement"] = pd.PeriodIndex(L["lancement"].str[:7], freq="M")

    gp_index = L[["g", "p", "pays"]].drop_duplicates().reset_index(drop=True)
    gp_key = {(r.g, r.p): i for i, r in gp_index.iterrows()}
    L["gp"] = [gp_key[(g, p)] for g, p in zip(L.g, L.p)]
    n_gp = len(gp_index)

    stock = np.zeros(n_gp)
    blocage_restant = np.zeros(n_gp, dtype=int)
    first = True
    ventes, stocks, receptions = [], [], []
    for t, m in enumerate(MOIS):
        actif = (L.lancement <= m).to_numpy()
        tendance = (1 + CROISSANCE_ANNUELLE) ** (t / 12)
        sais = np.array([saisonnalite(s, pa, m.month) for s, pa in zip(L.sais, L.pays)])
        bruit_gp = rng.lognormal(0, 0.10, n_gp)[L.gp]
        moyenne = L.base.to_numpy() * tendance * sais * bruit_gp * actif
        demande = rng.poisson(moyenne)
        attendu_gp = np.bincount(L.gp, weights=L.base.to_numpy() * tendance * sais * actif, minlength=n_gp)
        if first:
            stock = np.round(2.0 * attendu_gp)
            first = False

        # Commande pour couvrir ~2,2 mois de demande attendue (hors ruptures labo)
        commande = np.maximum(0, np.round(2.2 * attendu_gp - stock))
        for prod, gros, mois_r in RUPTURES_LABO:
            if str(m) in mois_r:
                for g in gros:
                    i = gp_key.get((g, prod))
                    if i is not None:
                        commande[i] = 0
        # Petites ruptures aléatoires côté labo (retard de production, blocage au port...)
        nouvelles = rng.random(n_gp) < 0.01
        blocage_restant[nouvelles] = rng.integers(2, 4, nouvelles.sum())
        commande[blocage_restant > 0] = 0
        blocage_restant = np.maximum(0, blocage_restant - 1)
        # Retours (avoirs) occasionnels : produits abîmés renvoyés au labo
        retour = np.where(rng.random(n_gp) < 0.02, -np.round(0.05 * stock), 0)
        recu = commande + retour
        disponible = stock + recu
        demande_gp = np.bincount(L.gp, weights=demande, minlength=n_gp)
        ratio = np.where(demande_gp > 0, np.minimum(1, disponible / np.maximum(demande_gp, 1)), 1)
        brut = demande * ratio[L.gp]
        vendu_lignes = np.floor(brut).astype(int)
        # Quand le stock ne suffit pas, on répartit exactement le stock disponible (méthode du plus fort reste)
        # pour que le grossiste tombe bien à 0 : c'est une vraie rupture.
        cible = np.where(ratio < 1, np.floor(disponible), np.bincount(L.gp, weights=vendu_lignes, minlength=n_gp))
        reste = (cible - np.bincount(L.gp, weights=vendu_lignes, minlength=n_gp)).astype(int)
        if (reste > 0).any():
            tmp = pd.DataFrame({"gp": L.gp.to_numpy(), "frac": brut - vendu_lignes})
            tmp["rang"] = tmp.groupby("gp").frac.rank(method="first", ascending=False)
            vendu_lignes = vendu_lignes + (tmp.rang.to_numpy() <= reste[L.gp]).astype(int) * (demande > vendu_lignes)
        vendu_gp = np.bincount(L.gp, weights=vendu_lignes, minlength=n_gp)
        stock_fin = disponible - vendu_gp

        v = L.loc[vendu_lignes > 0, ["g", "p", "loc"]].copy()
        v["qte"] = vendu_lignes[vendu_lignes > 0]
        v["mois"] = str(m)
        ventes.append(v)
        s = gp_index.copy()
        s["stock_fin"] = stock_fin.astype(int)
        s["mois"] = str(m)
        stocks.append(s[(attendu_gp > 0) | (stock_fin > 0)])
        r = gp_index.copy()
        r["commande"] = commande.astype(int)
        r["retour"] = retour.astype(int)
        r["mois"] = str(m)
        receptions.append(r[(commande > 0) | (retour < 0)])
        stock = stock_fin
    return (pd.concat(ventes, ignore_index=True), pd.concat(stocks, ignore_index=True),
            pd.concat(receptions, ignore_index=True))


lignes_part: dict[str, float] = {}


# ----------------------------------------------------------------------------------------------
# Écriture des fichiers, chacun au format de sa source
# ----------------------------------------------------------------------------------------------
def sans_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def variante_camsante(nom: str) -> str:
    """CamSanté saisit les localités à la main : majuscules, 'ème', sans accents, abréviations..."""
    tirage = rng.random()
    if tirage < 0.30:
        return nom
    if tirage < 0.50:
        return nom.upper()
    if tirage < 0.65:
        return nom.replace("1er ", "1ER ").replace("e ", "ème ", 1) if any(c.isdigit() for c in nom) else nom
    if tirage < 0.80:
        return sans_accents(nom)
    if tirage < 0.90:
        return nom.replace("Douala", "Dla").replace("Yaoundé", "Yde")
    # Juste le quartier, sans la ville (ex. « Bonamoussadi ») -> nécessite une table d'alias
    mots = nom.split(" ")
    return mots[-1] if len(mots) >= 3 else nom


def ecrire(df: pd.DataFrame, chemin: Path, **kw):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(chemin, index=False, **kw)


def main():
    if SORTIE.exists():
        shutil.rmtree(SORTIE)
    localites = construire_localites()
    produits = construire_produits()
    print(f"{len(localites)} localités, {len(ZONES)} zones, {len(produits)} produits")

    ventes, stocks, receptions = simuler(localites, produits)
    prix = produits.set_index("code_produit").prix_cession_ht
    nom_loc = localites.set_index("code_localite").nom_localite
    ean = produits.set_index("code_produit").ean13
    mn = produits.set_index("code_produit").code_mednova
    lib = produits.set_index("code_produit").libelle_produit
    ventes["ca"] = (ventes.qte * prix.loc[ventes.p].to_numpy() * MARGE_GROSSISTE).round(0)

    # ---------- ANOMALIES volontaires ----------
    # A1. SahelMed BF sous-déclare ses ventes de mars à mai 2026 (60 % déclaré, des lignes oubliées).
    sous_decl = (ventes.g == "G03") & ventes.mois.isin(["2026-03", "2026-04", "2026-05"])
    garde = rng.random(len(ventes)) > 0.15
    ventes.loc[sous_decl, "qte"] = np.floor(ventes.loc[sous_decl, "qte"] * 0.6).astype(int)
    ventes = ventes[~sous_decl | garde]
    ventes = ventes[ventes.qte > 0].copy()
    ventes["ca"] = (ventes.qte * prix.loc[ventes.p].to_numpy() * MARGE_GROSSISTE).round(0)
    # A2. Pharmaflux CI n'a jamais envoyé le fichier de novembre 2025.
    MOIS_MANQUANT_G02 = "2025-11"
    # A3. SahelMed BF a renvoyé juillet 2025 corrigé : la v1 avait oublié ~20 % des lignes.
    # A4. Le nouveau produit ATL-043 a un code MedNova absent de la table de correspondance.
    # A5. CamSanté écrit les localités à la main (variantes) et envoie en latin-1.
    # A6. Paiements/retours : avoirs à quantité négative dans l'ERP.

    # ---------- Référentiels du labo ----------
    ref = SORTIE / "referentiels"
    ecrire(produits[["code_produit", "libelle_produit", "classe_therapeutique", "prix_cession_ht", "date_lancement"]],
           ref / "produits.csv")
    ecrire(localites.drop(columns="poids"), ref / "localites.csv")
    gros = pd.DataFrame([(g, n, p, f"CLI-{410 + i * 7}", fmt) for i, (g, n, p, _, fmt) in enumerate(GROSSISTES)],
                        columns=["code_grossiste", "nom_grossiste", "code_pays", "code_client_erp", "format_fichiers"])
    ecrire(gros, ref / "grossistes.csv")
    ecrire(pd.DataFrame(PAYS, columns=["code_pays", "nom_pays", "devise"]), ref / "pays.csv")
    corr = pd.concat([
        pd.DataFrame({"code_grossiste": "G01", "code_produit_grossiste": produits.code_mednova, "code_produit": produits.code_produit}),
        pd.DataFrame({"code_grossiste": "G02", "code_produit_grossiste": produits.ean13, "code_produit": produits.code_produit}),
    ])
    corr = corr[~((corr.code_grossiste == "G01") & (corr.code_produit == PRODUIT_NOUVEAU[0]))]   # A4
    ecrire(corr, ref / "correspondance_produits.csv")
    ecrire(pd.DataFrame([(m, n, ",".join(z)) for m, n, z in DELEGUES],
                        columns=["matricule", "nom_delegue", "zones"]), ref / "delegues.csv")

    # ---------- Grossistes ----------
    for m in MOIS:
        mo = str(m)
        v = ventes[ventes.mois == mo]
        s = stocks[stocks.mois == mo]

        # G01 MedNova CI : CSV ';', décimale virgule, période MM/AAAA, codes MedNova
        d = v[v.g == "G01"]
        out = pd.DataFrame({"PERIODE": f"{m.month:02d}/{m.year}", "CODE_ART": mn.loc[d.p].to_numpy(),
                            "LIB_ART": lib.loc[d.p].str.upper().to_numpy(), "CODE_LOC": d["loc"].to_numpy(),
                            "QTE_VENDUE": d.qte.to_numpy(), "CA_HT": d.ca.to_numpy()})
        out["CA_HT"] = out.CA_HT.map(lambda x: f"{x:.2f}".replace(".", ","))
        ecrire(out, SORTIE / "grossistes/mednova_ci" / f"ventes_{m.year}{m.month:02d}.csv", sep=";")
        d = s[s.g == "G01"]
        ecrire(pd.DataFrame({"CODE_ART": mn.loc[d.p].to_numpy(), "STOCK_QTE": d.stock_fin.to_numpy()}),
               SORTIE / "grossistes/mednova_ci" / f"stocks_{m.year}{m.month:02d}.csv", sep=";")

        # G02 Pharmaflux CI : un classeur Excel par mois, 2 onglets, codes EAN
        if mo != MOIS_MANQUANT_G02:
            d = v[v.g == "G02"]
            dv = pd.DataFrame({"Mois": m.to_timestamp(), "EAN": ean.loc[d.p].to_numpy(), "Désignation": lib.loc[d.p].to_numpy(),
                               "Localité": d["loc"].to_numpy(), "Quantité": d.qte.to_numpy(), "Montant HT": d.ca.to_numpy()})
            d = s[s.g == "G02"]
            ds = pd.DataFrame({"EAN": ean.loc[d.p].to_numpy(), "Stock fin de mois": d.stock_fin.to_numpy()})
            chemin = SORTIE / "grossistes/pharmaflux_ci" / f"Pharmaflux_ventes_stocks_{mo}.xlsx"
            chemin.parent.mkdir(parents=True, exist_ok=True)
            with pd.ExcelWriter(chemin) as xw:
                dv.to_excel(xw, sheet_name="Ventes", index=False)
                ds.to_excel(xw, sheet_name="Stocks", index=False)

        # G03 SahelMed BF : CSV ',', UTF-8 avec BOM, dates ISO
        d = v[v.g == "G03"]
        out = pd.DataFrame({"date_periode": m.to_timestamp().date().isoformat(), "code_produit": d.p.to_numpy(),
                            "code_localite": d["loc"].to_numpy(), "quantite": d.qte.to_numpy(), "montant_ht": d.ca.to_numpy()})
        if mo == "2025-07":   # A3 : v1 incomplète, puis v2 complète
            ecrire(out.sample(frac=0.8, random_state=1).sort_index(), SORTIE / "grossistes/sahelmed_bf" / f"ventes_{mo}.csv",
                   encoding="utf-8-sig")
            ecrire(out, SORTIE / "grossistes/sahelmed_bf" / f"ventes_{mo}_v2.csv", encoding="utf-8-sig")
        else:
            ecrire(out, SORTIE / "grossistes/sahelmed_bf" / f"ventes_{mo}.csv", encoding="utf-8-sig")
        d = s[s.g == "G03"]
        ecrire(pd.DataFrame({"code_produit": d.p.to_numpy(), "stock_fin": d.stock_fin.to_numpy()}),
               SORTIE / "grossistes/sahelmed_bf" / f"stocks_{mo}.csv", encoding="utf-8-sig")

        # G04 CamSanté CM : CSV latin-1, colonnes en anglais, localités saisies à la main
        d = v[v.g == "G04"]
        out = pd.DataFrame({"period": f"{m.year}{m.month:02d}", "product_code": d.p.to_numpy(),
                            "product_name": lib.loc[d.p].to_numpy(),
                            "locality": [variante_camsante(nom_loc[c]) for c in d["loc"]],
                            "qty_sold": d.qte.to_numpy(), "amount_xaf": d.ca.to_numpy()})
        ecrire(out, SORTIE / "grossistes/camsante_cm" / f"sales_{m.year}{m.month:02d}.csv", encoding="latin-1")
        d = s[s.g == "G04"]
        ecrire(pd.DataFrame({"product_code": d.p.to_numpy(), "closing_stock": d.stock_fin.to_numpy()}),
               SORTIE / "grossistes/camsante_cm" / f"stock_{m.year}{m.month:02d}.csv", encoding="latin-1")

    # ---------- ERP : factures et avoirs aux grossistes (sell-in) ----------
    client = gros.set_index("code_grossiste").code_client_erp
    remise = {"G01": 0.03, "G02": 0.025, "G03": 0.04, "G04": 0.05}
    pieces, num = [], 250000
    for r in receptions.itertuples():
        m = pd.Period(r.mois, freq="M")
        if r.commande > 0:
            n = int(rng.integers(1, 4))
            parts = rng.multinomial(r.commande, [1 / n] * n)
            for q in parts:
                if q == 0:
                    continue
                if rng.random() < 0.08:   # expédié fin du mois précédent, reçu ce mois-ci
                    date = (m - 1).to_timestamp() + pd.Timedelta(days=int(rng.integers(27, (m - 1).days_in_month)))
                else:
                    date = m.to_timestamp() + pd.Timedelta(days=int(rng.integers(1, 26)))
                num += 1
                pieces.append((f"FA{num}", date, client[r.g], r.p, int(q), prix[r.p], remise[r.g], "FA"))
        if r.retour < 0:
            num += 1
            date = m.to_timestamp() + pd.Timedelta(days=int(rng.integers(5, 25)))
            pieces.append((f"AV{num}", date, client[r.g], r.p, int(r.retour), prix[r.p], remise[r.g], "AV"))
    erp = pd.DataFrame(pieces, columns=["num_piece", "date_piece", "code_client", "code_article", "quantite",
                                        "prix_unitaire_ht", "taux_remise", "type_piece"]).sort_values(["date_piece", "num_piece"])
    devise = {"CLI-431": "XAF"}
    erp["devise"] = erp.code_client.map(devise).fillna("XOF")
    for annee, d in erp.groupby(erp.date_piece.dt.year):
        d = d.assign(date_piece=d.date_piece.dt.strftime("%Y-%m-%d"))
        ecrire(d, SORTIE / "erp" / f"export_factures_{annee}.csv", sep=";")

    # ---------- Finance : objectifs par pays x produit, un mois par colonne ----------
    vp = ventes.assign(pays=ventes.g.map({g[0]: g[2] for g in GROSSISTES}))
    vp["val"] = vp.qte * prix.loc[vp.p].to_numpy()
    reel = vp.groupby(["pays", "p", "mois"]).val.sum().unstack(fill_value=0)
    for annee in (2024, 2025, 2026):
        cols = [c for c in reel.columns if c.startswith(str(annee))]
        obj = (reel[cols] * rng.uniform(0.98, 1.12, size=(len(reel), 1))).round(-3)
        if annee == 2026:   # l'objectif couvre aussi décembre : on prolonge novembre
            obj[f"{annee}-12"] = obj[f"{annee}-11"]
        obj.columns = [pd.Period(c).strftime("%b-%y") for c in obj.columns]
        obj = obj.reset_index().rename(columns={"pays": "Pays", "p": "Code produit"})
        chemin = SORTIE / "finance" / f"objectifs_{annee}.xlsx"
        chemin.parent.mkdir(parents=True, exist_ok=True)
        with pd.ExcelWriter(chemin) as xw:
            pd.DataFrame({"Objectifs de ventes (valeur au prix de cession HT, FCFA)": []}).to_excel(xw, sheet_name="Objectifs", index=False)
            obj.to_excel(xw, sheet_name="Objectifs", index=False, startrow=2)

    # ---------- CRM terrain : visites des délégués ----------
    visites = []
    jours = pd.bdate_range("2024-01-01", "2026-11-30")
    for mat, _, zones in DELEGUES:
        locs = localites[localites.code_zone.isin(zones)].code_localite.to_numpy()
        for j in jours:
            if rng.random() < 0.12:       # congés, réunions, formation
                continue
            for loc in rng.choice(locs, size=int(rng.integers(1, 3)), replace=False):
                visites.append((mat, j.date().isoformat(), loc, int(rng.integers(2, 8))))
    ecrire(pd.DataFrame(visites, columns=["matricule", "date_visite", "code_localite", "nb_pharmacies_visitees"]),
           SORTIE / "crm" / "visites_terrain.csv")

    nb = ventes.groupby("mois").size()
    print(f"Ventes : {len(ventes):,} lignes ({nb.min():,} à {nb.max():,} par mois)".replace(",", " "))
    print(f"ERP : {len(erp):,} pièces ; visites : {len(visites):,}".replace(",", " "))
    print(f"Fichiers écrits dans {SORTIE}")


if __name__ == "__main__":
    main()
