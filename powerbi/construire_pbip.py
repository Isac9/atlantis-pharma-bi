"""Construit le projet Power BI (format PBIP : modèle sémantique en TMDL + rapport en PBIR, tout en texte).

Pourquoi un script ? Le modèle (tables, relations, mesures DAX, rôles de sécurité) est décrit ici une seule fois,
en clair, versionnable dans Git. Le script écrit les fichiers que Power BI Desktop ouvre directement.

Usage : python powerbi/construire_pbip.py
Puis ouvrir powerbi/AtlantisPharma.pbip avec Power BI Desktop et cliquer sur « Actualiser ».
"""
from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path

ICI = Path(__file__).resolve().parent
NOM = "AtlantisPharma"
MODELE = ICI / f"{NOM}.SemanticModel"
RAPPORT = ICI / f"{NOM}.Report"
DOSSIER_GOLD = str((ICI.parent / "data" / "gold").resolve()) + "\\"
THEME = "Fluent2-CY26SU12"
THEME_SOURCE = Path(r"C:\Program Files\Microsoft Power BI Desktop\bin\WebView2Resources\minerva\sharedresources\BaseThemes") / f"{THEME}.json"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric"


def guid(*cles: str) -> str:
    """GUID stable : le même objet garde le même identifiant à chaque reconstruction (diffs Git propres)."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "atlantis/" + "/".join(cles)))


def nom_court(*cles: str) -> str:
    return guid(*cles).replace("-", "")[:20]


def q(nom: str) -> str:
    """Nom TMDL : entre apostrophes s'il contient autre chose que lettres/chiffres/_."""
    return nom if nom.replace("_", "").isalnum() and nom.isascii() else "'" + nom.replace("'", "''") + "'"


# ================================================================================================
# 1. MODÈLE SÉMANTIQUE
# ================================================================================================
# table -> liste de (colonne, type M, type TMDL, options)
T, N, I, D = "type text", "type number", "Int64.Type", "type date"
TYPES_TMDL = {T: "string", N: "double", I: "int64", D: "dateTime"}

TABLES = {
    "dim_date": [("date", D), ("annee", I), ("num_mois", I), ("nom_mois", T), ("mois_annee", T),
                 ("annee_mois", T), ("trimestre", T), ("debut_mois", D)],
    "dim_pays": [("code_pays", T), ("nom_pays", T), ("devise", T)],
    "dim_produit": [("code_produit", T), ("libelle_produit", T), ("classe_therapeutique", T),
                    ("prix_cession_ht", N), ("date_lancement", D), ("statut_produit", T)],
    "dim_localite": [("code_localite", T), ("nom_localite", T), ("code_zone", T), ("nom_zone", T), ("code_pays", T)],
    "dim_grossiste": [("code_grossiste", T), ("nom_grossiste", T), ("code_pays", T), ("format_fichiers", T)],
    "dim_delegue": [("matricule", T), ("nom_delegue", T), ("zones", T)],
    "fct_sell_out": [("mois", D), ("code_grossiste", T), ("code_pays", T), ("code_produit", T), ("code_localite", T),
                     ("qte_sell_out", I), ("ca_sell_out", N), ("montant_declare_grossiste", N)],
    "fct_sell_in": [("num_piece", T), ("type_piece", T), ("date_piece", D), ("mois", D), ("code_grossiste", T),
                    ("code_pays", T), ("code_produit", T), ("qte_sell_in", I), ("montant_brut", N), ("montant_net", N),
                    ("devise", T)],
    "fct_stocks": [("mois", D), ("code_grossiste", T), ("code_pays", T), ("code_produit", T), ("stock_fin_qte", I),
                   ("stock_fin_valeur", N), ("en_rupture", I)],
    "fct_objectifs": [("mois", D), ("code_pays", T), ("code_produit", T), ("objectif_ca", N)],
    "fct_visites": [("date_visite", D), ("matricule", T), ("code_localite", T), ("code_pays", T),
                    ("nb_pharmacies_visitees", I)],
    "qualite_controles": [("code_controle", T), ("controle", T), ("code_grossiste", T), ("code_pays", T), ("mois", D),
                          ("valeur", N), ("seuil", N), ("statut", T), ("detail", T), ("nom_grossiste", T),
                          ("est_echec", I)],
    "dictionnaire_kpi": [("domaine", T), ("indicateur", T), ("definition", T), ("regle_de_calcul", T), ("source", T),
                         ("proprietaire_metier", T), ("niveau_fiabilite", T), ("frequence", T)],
    "securite_utilisateurs": [("email", T), ("code_pays", T)],
}
DESCRIPTIONS_TABLES = {
    "dim_date": "Calendrier jour par jour, marqué comme table de dates.",
    "fct_sell_out": "Ventes des grossistes aux pharmacies (mois x grossiste x produit x localité).",
    "fct_sell_in": "Factures et avoirs du labo aux grossistes (export ERP).",
    "fct_stocks": "Stocks de fin de mois chez les grossistes. Semi-additif : ne jamais sommer plusieurs mois.",
    "fct_objectifs": "Objectifs de la finance par mois, pays et produit (pas de détail par zone).",
    "qualite_controles": "Résultat des contrôles qualité calculés par dbt à chaque chargement.",
    "dictionnaire_kpi": "Dictionnaire des indicateurs : définition, règle de calcul, source, propriétaire.",
    "securite_utilisateurs": "Table de sécurité : quel utilisateur voit quel pays (RLS dynamique). Masquée.",
}
CACHEES = {"securite_utilisateurs"}
# Colonnes techniques (clés) masquées dans les tables de faits : on filtre par les dimensions.
CLES = {"code_grossiste", "code_pays", "code_produit", "code_localite", "matricule", "mois", "date_piece", "date_visite"}

RELATIONS = [
    ("fct_sell_out", "mois", "dim_date", "date"), ("fct_sell_out", "code_pays", "dim_pays", "code_pays"),
    ("fct_sell_out", "code_produit", "dim_produit", "code_produit"),
    ("fct_sell_out", "code_localite", "dim_localite", "code_localite"),
    ("fct_sell_out", "code_grossiste", "dim_grossiste", "code_grossiste"),
    ("fct_sell_in", "date_piece", "dim_date", "date"), ("fct_sell_in", "code_pays", "dim_pays", "code_pays"),
    ("fct_sell_in", "code_produit", "dim_produit", "code_produit"),
    ("fct_sell_in", "code_grossiste", "dim_grossiste", "code_grossiste"),
    ("fct_stocks", "mois", "dim_date", "date"), ("fct_stocks", "code_pays", "dim_pays", "code_pays"),
    ("fct_stocks", "code_produit", "dim_produit", "code_produit"),
    ("fct_stocks", "code_grossiste", "dim_grossiste", "code_grossiste"),
    ("fct_objectifs", "mois", "dim_date", "date"), ("fct_objectifs", "code_pays", "dim_pays", "code_pays"),
    ("fct_objectifs", "code_produit", "dim_produit", "code_produit"),
    ("fct_visites", "date_visite", "dim_date", "date"), ("fct_visites", "code_pays", "dim_pays", "code_pays"),
    ("fct_visites", "code_localite", "dim_localite", "code_localite"),
    ("fct_visites", "matricule", "dim_delegue", "matricule"),
    ("qualite_controles", "mois", "dim_date", "date"), ("qualite_controles", "code_pays", "dim_pays", "code_pays"),
    ("qualite_controles", "code_grossiste", "dim_grossiste", "code_grossiste"),
]

FCFA, PCT, DEC1, ENTIER = "#,0", "0.0 %;-0.0 %;0.0 %", "#,0.0", "#,0"
# (dossier, nom, DAX, format, description)
MESURES = [
    ("Ventes", "CA Sell-out", "SUM ( fct_sell_out[ca_sell_out] )", FCFA,
     "Valeur des ventes des grossistes aux pharmacies, au prix de cession labo HT (FCFA)."),
    ("Ventes", "Qté Sell-out", "SUM ( fct_sell_out[qte_sell_out] )", ENTIER, "Boîtes vendues par les grossistes."),
    ("Ventes", "Dernier mois de ventes", "CALCULATE ( MAX ( fct_sell_out[mois] ), REMOVEFILTERS () )", "dd/mm/yyyy",
     "Dernier mois pour lequel des ventes ont été chargées. Sert à comparer à périmètre égal."),
    ("Ventes", "CA Sell-out N-1",
     "VAR FinComparable = EOMONTH ( [Dernier mois de ventes], 0 )\n"
     "VAR DatesComparables = FILTER ( VALUES ( dim_date[date] ), dim_date[date] <= FinComparable )\n"
     "RETURN CALCULATE ( [CA Sell-out], SAMEPERIODLASTYEAR ( DatesComparables ) )", FCFA,
     "CA Sell-out de la même période un an plus tôt, limitée aux mois déjà chargés cette année (périmètre égal)."),
    ("Ventes", "Évolution vs N-1 %", "DIVIDE ( [CA Sell-out] - [CA Sell-out N-1], [CA Sell-out N-1] )", PCT,
     "Croissance du CA Sell-out par rapport à N-1."),
    ("Ventes", "CA Sell-out YTD", "TOTALYTD ( [CA Sell-out], dim_date[date] )", FCFA,
     "CA Sell-out cumulé depuis le 1er janvier."),
    ("Ventes", "Objectif CA",
     "VAR DernierMois = [Dernier mois de ventes]\n"
     "RETURN CALCULATE ( SUM ( fct_objectifs[objectif_ca] ), KEEPFILTERS ( dim_date[date] <= DernierMois ) )", FCFA,
     "Objectif de la finance, limité aux mois déjà chargés. N'existe pas par zone : à lire par pays ou produit."),
    ("Ventes", "Réalisation objectif %", "DIVIDE ( [CA Sell-out], [Objectif CA] )", PCT,
     "CA Sell-out / Objectif CA."),
    ("Ventes", "Écart vs objectif", "[CA Sell-out] - [Objectif CA]", FCFA, "CA Sell-out moins l'objectif."),
    ("Sell-in", "CA Sell-in net", "SUM ( fct_sell_in[montant_net] )", FCFA,
     "Facturé par le labo aux grossistes, après remise, avoirs déduits (FCFA)."),
    ("Sell-in", "Qté Sell-in", "SUM ( fct_sell_in[qte_sell_in] )", ENTIER, "Boîtes facturées, avoirs déduits."),
    ("Sell-in", "Ratio Sell-out / Sell-in", "DIVIDE ( [Qté Sell-out], [Qté Sell-in] )", "0.00",
     "Boîtes revendues par boîte livrée : < 1 le stock grossiste monte, > 1 il baisse."),
    ("Stocks", "Dernier mois de stock", "MAX ( fct_stocks[mois] )", "dd/mm/yyyy",
     "Dernier mois avec un stock dans la sélection."),
    ("Stocks", "Stock fin (Qté)",
     "VAR DernierMois = [Dernier mois de stock]\nRETURN CALCULATE ( SUM ( fct_stocks[stock_fin_qte] ), dim_date[date] = DernierMois )",
     ENTIER, "Stock du dernier mois de la période (semi-additif : on ne somme jamais plusieurs mois)."),
    ("Stocks", "Stock fin (Valeur)",
     "VAR DernierMois = [Dernier mois de stock]\nRETURN CALCULATE ( SUM ( fct_stocks[stock_fin_valeur] ), dim_date[date] = DernierMois )",
     FCFA, "Valeur du stock de fin de période au prix de cession HT."),
    ("Stocks", "Ventes moyennes 3 mois (Qté)",
     "VAR DernierMois = [Dernier mois de stock]\n"
     "RETURN DIVIDE ( CALCULATE ( [Qté Sell-out], DATESINPERIOD ( dim_date[date], DernierMois, -3, MONTH ) ), 3 )",
     ENTIER, "Moyenne mensuelle des ventes sur les 3 mois qui finissent au dernier mois de stock."),
    ("Stocks", "Couverture de stock (mois)", "DIVIDE ( [Stock fin (Qté)], [Ventes moyennes 3 mois (Qté)] )", DEC1,
     "Nombre de mois de ventes couverts par le stock."),
    ("Stocks", "Taux de rupture %", "DIVIDE ( SUM ( fct_stocks[en_rupture] ), COUNTROWS ( fct_stocks ) )", PCT,
     "Part des couples produit x grossiste x mois à stock nul."),
    ("Qualité", "Nb contrôles en échec", "SUM ( qualite_controles[est_echec] ) + 0", ENTIER,
     "Nombre de contrôles qualité au statut Échec."),
    ("Qualité", "Taux de conformité %",
     "1 - DIVIDE ( [Nb contrôles en échec], CALCULATE ( COUNTROWS ( qualite_controles ), qualite_controles[statut] IN { \"OK\", \"Échec\" } ) )",
     PCT, "Part des contrôles réussis (hors 'Non calculable' et 'Info')."),
    ("Terrain", "Nb pharmacies visitées", "SUM ( fct_visites[nb_pharmacies_visitees] )", ENTIER,
     "Pharmacies visitées par les délégués médicaux."),
]

ROLES_STATIQUES = [("Filiale Côte d'Ivoire", "CI"), ("Filiale Burkina Faso", "BF"), ("Filiale Cameroun", "CM")]
FILTRE_DYNAMIQUE = ("[code_pays] IN CALCULATETABLE ( VALUES ( securite_utilisateurs[code_pays] ), "
                    "securite_utilisateurs[email] = LOWER ( USERPRINCIPALNAME () ) )")


def tmdl_table(nom: str, colonnes) -> str:
    l = []
    if nom in DESCRIPTIONS_TABLES:
        l.append(f"/// {DESCRIPTIONS_TABLES[nom]}")
    l.append(f"table {q(nom)}")
    l.append(f"\tlineageTag: {guid('table', nom)}")
    if nom == "dim_date":
        l.append("\tdataCategory: Time")
    if nom in CACHEES:
        l.append("\tisHidden")
    l.append("")
    for col, typ in colonnes:
        l.append(f"\tcolumn {q(col)}")
        l.append(f"\t\tdataType: {TYPES_TMDL[typ]}")
        if nom == "dim_date" and col == "date":
            l.append("\t\tisKey")
        if typ == D:
            l.append("\t\tformatString: dd/mm/yyyy")
        elif typ in (I, N):
            l.append(f"\t\tformatString: {'0' if col in ('annee', 'num_mois') else '#,0'}")
        est_cle = nom.startswith(("fct_", "qualite")) and col in CLES and not (nom == "qualite_controles" and col == "mois")
        if est_cle or nom in CACHEES:
            l.append("\t\tisHidden")
        l.append(f"\t\tlineageTag: {guid('col', nom, col)}")
        somme = typ in (I, N) and col not in ("annee", "num_mois", "prix_cession_ht", "valeur", "seuil")
        l.append(f"\t\tsummarizeBy: {'sum' if somme else 'none'}")
        l.append(f"\t\tsourceColumn: {col}")
        if nom == "dim_date" and col in ("nom_mois", "mois_annee"):
            l.append(f"\t\tsortByColumn: {'num_mois' if col == 'nom_mois' else 'debut_mois'}")
        l.append("")
        l.append("\t\tannotation SummarizationSetBy = Automatic")
        l.append("")
    types_m = ", ".join(f'{{"{c}", {t}}}' for c, t in colonnes)
    l += [
        f"\tpartition {q(nom)} = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\t\tlet",
        f'\t\t\t\t    Source = Csv.Document(File.Contents(DossierDonnees & "{nom}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "\t\t\t\t    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
        f'\t\t\t\t    Types = Table.TransformColumnTypes(Entetes, {{{types_m}}}, "en-US")',
        "\t\t\t\tin",
        "\t\t\t\t    Types",
        "",
        "\tannotation PBI_ResultType = Table",
        "",
    ]
    return "\n".join(l)


def tmdl_mesures() -> str:
    l = ["/// Toutes les mesures DAX du modèle, rangées par dossier.", "table Mesures",
         f"\tlineageTag: {guid('table', 'Mesures')}", ""]
    for dossier, nom, dax, fmt, desc in MESURES:
        l.append(f"\t/// {desc}")
        if "\n" in dax:
            l.append(f"\tmeasure {q(nom)} = ```")
            l += [f"\t\t\t{x}" for x in dax.split("\n")]
            l.append("\t\t\t```")
        else:
            l.append(f"\tmeasure {q(nom)} = {dax}")
        l.append(f"\t\tformatString: {fmt}")
        l.append(f"\t\tdisplayFolder: {dossier}")
        l.append(f"\t\tlineageTag: {guid('mesure', nom)}")
        l.append("")
    l += ["\tcolumn Colonne", "\t\tdataType: string", "\t\tisHidden", f"\t\tlineageTag: {guid('col', 'Mesures', 'Colonne')}",
          "\t\tsummarizeBy: none", "\t\tisNameInferred", "\t\tsourceColumn: [Colonne]", "",
          "\t\tannotation SummarizationSetBy = Automatic", "",
          "\tpartition Mesures = calculated", "\t\tmode: import", '\t\tsource = ROW ( "Colonne", "" )', "",
          "\tannotation PBI_Id = " + nom_court("mesures-id"), ""]
    return "\n".join(l)


def construire_modele():
    if MODELE.exists():
        shutil.rmtree(MODELE)
    d = MODELE / "definition"
    (d / "tables").mkdir(parents=True)
    (d / "roles").mkdir()
    (MODELE / "definition.pbism").write_text(json.dumps({
        "$schema": f"{SCHEMA}/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2", "settings": {}}, indent=2), encoding="utf-8")
    (d / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1600\n\n", encoding="utf-8")
    ordre = ["Mesures"] + list(TABLES)
    (d / "model.tmdl").write_text("\n".join([
        "model Model",
        "\tculture: fr-FR",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tdiscourageImplicitMeasures",
        "\tsourceQueryCulture: fr-FR",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        f"annotation PBI_QueryOrder = {json.dumps(['DossierDonnees'] + list(TABLES))}",
        "",
        "annotation __PBI_TimeIntelligenceEnabled = 0",
        "",
        "annotation PBI_ProTooling = [\"DevMode\"]",
        "",
    ] + [f"ref table {q(t)}" for t in ordre] + [""] + [f"ref role {q(r)}" for r, _ in ROLES_STATIQUES]
        + ["ref role 'Par utilisateur (dynamique)'", "", "ref cultureInfo fr-FR", ""]), encoding="utf-8")
    (d / "expressions.tmdl").write_text("\n".join([
        "/// Dossier où se trouvent les CSV exportés par export/exporter_marts.py (finir par \\).",
        f'expression DossierDonnees = "{DOSSIER_GOLD}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
        f"\tlineageTag: {guid('param', 'DossierDonnees')}",
        "",
        "\tannotation PBI_ResultType = Text",
        "",
        "\tannotation PBI_NavigationStepName = Navigation",
        "",
    ]), encoding="utf-8")
    (d / "tables" / "Mesures.tmdl").write_text(tmdl_mesures(), encoding="utf-8")
    for nom, cols in TABLES.items():
        (d / "tables" / f"{nom}.tmdl").write_text(tmdl_table(nom, cols), encoding="utf-8")
    rel = []
    for f_t, f_c, t_t, t_c in RELATIONS:
        rel += [f"relationship {guid('rel', f_t, f_c, t_t)}", f"\tfromColumn: {f_t}.{f_c}", f"\ttoColumn: {t_t}.{t_c}", ""]
    (d / "relationships.tmdl").write_text("\n".join(rel), encoding="utf-8")
    for nom_role, pays in ROLES_STATIQUES:
        filtre = f'[code_pays] = "{pays}"'
        (d / "roles" / f"{nom_role.replace(chr(39), '')}.tmdl").write_text("\n".join([
            f"/// Ne voit que les données de la filiale {pays}.",
            f"role {q(nom_role)}", "\tmodelPermission: read", "",
            f"\ttablePermission dim_pays = {filtre}", "", f"\ttablePermission dim_grossiste = {filtre}", "",
            f"\ttablePermission dim_localite = {filtre}", "", "\ttablePermission securite_utilisateurs = FALSE ()", "",
            f"\tannotation PBI_Id = {nom_court('role', nom_role)}", ""]), encoding="utf-8")
    (d / "roles" / "Par utilisateur (dynamique).tmdl").write_text("\n".join([
        "/// Chaque utilisateur voit les pays listés pour son e-mail dans la table securite_utilisateurs.",
        "role 'Par utilisateur (dynamique)'", "\tmodelPermission: read", "",
        f"\ttablePermission dim_pays = {FILTRE_DYNAMIQUE}", "",
        f"\ttablePermission dim_grossiste = {FILTRE_DYNAMIQUE}", "",
        f"\ttablePermission dim_localite = {FILTRE_DYNAMIQUE}", "",
        "\ttablePermission securite_utilisateurs = [email] = LOWER ( USERPRINCIPALNAME () )", "",
        f"\tannotation PBI_Id = {nom_court('role', 'dynamique')}", ""]), encoding="utf-8")
    (d / "cultures").mkdir()
    (d / "cultures" / "fr-FR.tmdl").write_text("cultureInfo fr-FR\n\n", encoding="utf-8")


# ================================================================================================
# 2. RAPPORT (PBIR)
# ================================================================================================
def mesure(nom):
    return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": "Mesures"}}, "Property": nom}},
            "queryRef": f"Mesures.{nom}", "nativeQueryRef": nom}


def colonne(table, col, alias=None):
    p = {"field": {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": col}},
         "queryRef": f"{table}.{col}", "nativeQueryRef": col}
    if alias:
        p["displayName"] = alias
    return p


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def visuel(page, n, type_, x, y, w, h, roles, titre=None, objets=None, tri=None):
    v = {"visualType": type_, "query": {"queryState": {r: {"projections": p} for r, p in roles.items()}},
         "drillFilterOtherVisuals": True}
    if tri:
        v["query"]["sortDefinition"] = {"sort": [{"field": tri[0]["field"], "direction": tri[1]}], "isDefaultSort": True}
    if objets:
        v["objects"] = objets
    if titre:
        v["visualContainerObjects"] = {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{titre}'")}}]}
    return {
        "$schema": f"{SCHEMA}/item/report/definition/visualContainer/2.4.0/schema.json",
        "name": nom_court("visuel", page, str(n)),
        "position": {"x": x, "y": y, "z": n * 1000, "width": w, "height": h, "tabOrder": n * 1000},
        "visual": v,
    }


def segment(page, n, x, y, w, table, col, titre):
    return visuel(page, n, "slicer", x, y, w, 60, {"Values": [colonne(table, col)]}, titre,
                  {"data": [{"properties": {"mode": lit("'Dropdown'")}}]})


def carte(page, n, x, y, nom, w=220):
    return visuel(page, n, "card", x, y, w, 110, {"Values": [mesure(nom)]}, nom)


def pages():
    P = []
    # --- 1. Synthèse
    v = [segment("synthese", 1, 20, 10, 200, "dim_date", "annee", "Année"),
         segment("synthese", 2, 230, 10, 220, "dim_pays", "nom_pays", "Pays"),
         carte("synthese", 3, 20, 85, "CA Sell-out", 290), carte("synthese", 4, 330, 85, "Évolution vs N-1 %", 290),
         carte("synthese", 5, 640, 85, "Réalisation objectif %", 290), carte("synthese", 6, 950, 85, "Taux de rupture %", 310),
         visuel("synthese", 7, "lineChart", 20, 210, 780, 490,
                {"Category": [colonne("dim_date", "mois_annee", "Mois")],
                 "Y": [mesure("CA Sell-out"), mesure("Objectif CA"), mesure("CA Sell-out N-1")]},
                "CA Sell-out, objectif et N-1 par mois"),
         visuel("synthese", 8, "clusteredBarChart", 820, 210, 440, 230,
                {"Category": [colonne("dim_pays", "nom_pays", "Pays")], "Y": [mesure("CA Sell-out")]},
                "CA Sell-out par pays", tri=(mesure("CA Sell-out"), "Descending")),
         visuel("synthese", 9, "clusteredBarChart", 820, 455, 440, 245,
                {"Category": [colonne("dim_produit", "classe_therapeutique", "Classe")], "Y": [mesure("Réalisation objectif %")]},
                "Réalisation de l'objectif par classe", tri=(mesure("Réalisation objectif %"), "Descending"))]
    P.append(("synthese", "Synthèse groupe", v))
    # --- 2. Ventes par zone et produit
    v = [segment("ventes", 1, 20, 10, 200, "dim_date", "annee", "Année"),
         segment("ventes", 2, 230, 10, 220, "dim_pays", "nom_pays", "Pays"),
         segment("ventes", 3, 460, 10, 260, "dim_produit", "classe_therapeutique", "Classe thérapeutique"),
         visuel("ventes", 4, "clusteredBarChart", 20, 85, 500, 615,
                {"Category": [colonne("dim_localite", "nom_zone", "Zone")], "Y": [mesure("CA Sell-out")]},
                "CA Sell-out par zone", tri=(mesure("CA Sell-out"), "Descending")),
         visuel("ventes", 5, "tableEx", 540, 85, 720, 615,
                {"Values": [colonne("dim_produit", "libelle_produit", "Produit"), mesure("Qté Sell-out"), mesure("CA Sell-out"),
                            mesure("Évolution vs N-1 %"), mesure("Réalisation objectif %")]},
                "Performance par produit", tri=(mesure("CA Sell-out"), "Descending"))]
    P.append(("ventes", "Ventes par zone et produit", v))
    # --- 3. Stocks et ruptures
    v = [segment("stocks", 1, 20, 10, 200, "dim_date", "annee", "Année"),
         segment("stocks", 2, 230, 10, 220, "dim_pays", "nom_pays", "Pays"),
         segment("stocks", 3, 460, 10, 240, "dim_grossiste", "nom_grossiste", "Grossiste"),
         carte("stocks", 4, 20, 85, "Stock fin (Valeur)", 300), carte("stocks", 5, 340, 85, "Couverture de stock (mois)", 300),
         carte("stocks", 6, 660, 85, "Taux de rupture %", 300), carte("stocks", 7, 980, 85, "Ratio Sell-out / Sell-in", 280),
         visuel("stocks", 8, "lineChart", 20, 210, 600, 490,
                {"Category": [colonne("dim_date", "mois_annee", "Mois")], "Y": [mesure("Taux de rupture %")]},
                "Taux de rupture par mois"),
         visuel("stocks", 9, "tableEx", 640, 210, 620, 490,
                {"Values": [colonne("dim_produit", "libelle_produit", "Produit"), mesure("Stock fin (Qté)"),
                            mesure("Ventes moyennes 3 mois (Qté)"), mesure("Couverture de stock (mois)"), mesure("Taux de rupture %")]},
                "Stock et couverture par produit", tri=(mesure("Couverture de stock (mois)"), "Ascending"))]
    P.append(("stocks", "Stocks et ruptures", v))
    # --- 4. Sell-in / sell-out
    v = [segment("flux", 1, 20, 10, 200, "dim_date", "annee", "Année"),
         segment("flux", 2, 230, 10, 240, "dim_grossiste", "nom_grossiste", "Grossiste"),
         visuel("flux", 3, "lineChart", 20, 85, 1240, 330,
                {"Category": [colonne("dim_date", "mois_annee", "Mois")], "Y": [mesure("Qté Sell-in"), mesure("Qté Sell-out")]},
                "Boîtes livrées (sell-in) et revendues (sell-out) par mois"),
         visuel("flux", 4, "tableEx", 20, 430, 1240, 270,
                {"Values": [colonne("dim_grossiste", "nom_grossiste", "Grossiste"), mesure("CA Sell-in net"), mesure("Qté Sell-in"),
                            mesure("Qté Sell-out"), mesure("Ratio Sell-out / Sell-in"), mesure("Stock fin (Qté)")]},
                "Synthèse par grossiste")]
    P.append(("flux", "Sell-in et sell-out", v))
    # --- 5. Qualité des données
    v = [segment("qualite", 1, 20, 10, 200, "dim_date", "annee", "Année"),
         segment("qualite", 2, 230, 10, 240, "qualite_controles", "statut", "Statut"),
         carte("qualite", 3, 490, 10, "Taux de conformité %", 300), carte("qualite", 4, 810, 10, "Nb contrôles en échec", 300),
         visuel("qualite", 5, "clusteredBarChart", 20, 135, 420, 565,
                {"Category": [colonne("qualite_controles", "controle", "Contrôle")], "Y": [mesure("Nb contrôles en échec")]},
                "Échecs par contrôle", tri=(mesure("Nb contrôles en échec"), "Descending")),
         visuel("qualite", 6, "tableEx", 460, 135, 800, 565,
                {"Values": [colonne("dim_date", "mois_annee", "Mois"), colonne("qualite_controles", "nom_grossiste", "Grossiste"),
                            colonne("qualite_controles", "controle", "Contrôle"), colonne("qualite_controles", "statut", "Statut"),
                            colonne("qualite_controles", "detail", "Détail")]},
                "Détail des contrôles (filtrer le statut sur Échec)")]
    P.append(("qualite", "Qualité des données", v))
    # --- 6. Activité terrain
    v = [segment("terrain", 1, 20, 10, 200, "dim_date", "annee", "Année"),
         segment("terrain", 2, 230, 10, 220, "dim_pays", "nom_pays", "Pays"),
         visuel("terrain", 3, "clusteredBarChart", 20, 85, 600, 615,
                {"Category": [colonne("dim_delegue", "nom_delegue", "Délégué")], "Y": [mesure("Nb pharmacies visitées")]},
                "Pharmacies visitées par délégué", tri=(mesure("Nb pharmacies visitées"), "Descending")),
         visuel("terrain", 4, "tableEx", 640, 85, 620, 615,
                {"Values": [colonne("dim_localite", "nom_zone", "Zone"), mesure("Nb pharmacies visitées"), mesure("CA Sell-out"),
                            mesure("Évolution vs N-1 %")]},
                "Visites et ventes par zone", tri=(mesure("Nb pharmacies visitées"), "Descending"))]
    P.append(("terrain", "Activité terrain", v))
    # --- 7. Dictionnaire des KPI
    v = [segment("dico", 1, 20, 10, 260, "dictionnaire_kpi", "domaine", "Domaine"),
         visuel("dico", 2, "tableEx", 20, 85, 1240, 615,
                {"Values": [colonne("dictionnaire_kpi", "domaine", "Domaine"), colonne("dictionnaire_kpi", "indicateur", "Indicateur"),
                            colonne("dictionnaire_kpi", "definition", "Définition"),
                            colonne("dictionnaire_kpi", "regle_de_calcul", "Règle de calcul"),
                            colonne("dictionnaire_kpi", "source", "Source"),
                            colonne("dictionnaire_kpi", "proprietaire_metier", "Propriétaire"),
                            colonne("dictionnaire_kpi", "niveau_fiabilite", "Fiabilité")]},
                "Dictionnaire des indicateurs")]
    P.append(("dico", "Dictionnaire des KPI", v))
    return P


def construire_rapport():
    if RAPPORT.exists():
        shutil.rmtree(RAPPORT)
    d = RAPPORT / "definition"
    (d / "pages").mkdir(parents=True)
    ecrire_json(RAPPORT / "definition.pbir", {
        "$schema": f"{SCHEMA}/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NOM}.SemanticModel"}}})
    ecrire_json(d / "version.json", {"$schema": f"{SCHEMA}/item/report/definition/versionMetadata/1.0.0/schema.json",
                                     "version": "2.0.0"})
    theme_dest = RAPPORT / "StaticResources" / "SharedResources" / "BaseThemes" / f"{THEME}.json"
    theme_dest.parent.mkdir(parents=True)
    shutil.copy(THEME_SOURCE, theme_dest)
    ecrire_json(d / "report.json", {
        "$schema": f"{SCHEMA}/item/report/definition/report/3.0.0/schema.json",
        "themeCollection": {"baseTheme": {"name": THEME, "reportVersionAtImport": {"visual": "2.4.0", "report": "3.0.0", "page": "2.1.0"},
                                          "type": "SharedResources"}},
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources",
                              "items": [{"name": THEME, "path": f"BaseThemes/{THEME}.json", "type": "BaseTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True},
    })
    liste = pages()
    ecrire_json(d / "pages" / "pages.json", {"$schema": f"{SCHEMA}/item/report/definition/pagesMetadata/1.0.0/schema.json",
                                             "pageOrder": [nom_court("page", p) for p, _, _ in liste],
                                             "activePageName": nom_court("page", liste[0][0])})
    for p, titre, visuels in liste:
        dp = d / "pages" / nom_court("page", p)
        ecrire_json(dp / "page.json", {"$schema": f"{SCHEMA}/item/report/definition/page/2.1.0/schema.json",
                                       "name": nom_court("page", p), "displayName": titre,
                                       "displayOption": "FitToPage", "height": 720, "width": 1280})
        for v in visuels:
            ecrire_json(dp / "visuals" / v["name"] / "visual.json", v)


def ecrire_json(chemin: Path, obj):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    construire_modele()
    construire_rapport()
    ecrire_json(ICI / f"{NOM}.pbip", {"$schema": f"{SCHEMA}/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                                      "artifacts": [{"report": {"path": f"{NOM}.Report"}}],
                                      "settings": {"enableAutoRecovery": True}})
    print(f"Projet Power BI écrit : {ICI / (NOM + '.pbip')}")
    print(f"Source des données (paramètre DossierDonnees) : {DOSSIER_GOLD}")


if __name__ == "__main__":
    main()
