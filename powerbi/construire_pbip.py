"""Construit le projet Power BI (format PBIP : modèle sémantique en TMDL + rapport en PBIR, tout en texte).

Pourquoi un script ? Le modèle (tables, relations, mesures DAX, rôles de sécurité) est décrit ici une seule fois,
en clair, versionnable dans Git. Le script écrit les fichiers que Power BI Desktop ouvre directement.

Usage : python powerbi/construire_pbip.py
Puis ouvrir powerbi/AtlantisPharma.pbip avec Power BI Desktop et cliquer sur « Actualiser ».
"""
from __future__ import annotations

import json
import os
import shutil
import uuid
from pathlib import Path

import design

ICI = Path(__file__).resolve().parent
SORTIE = Path(os.environ.get("ATLANTIS_SORTIE", ICI))   # autre dossier pour un essai sans toucher au projet
NOM = "AtlantisPharma"
MODELE = SORTIE / f"{NOM}.SemanticModel"
RAPPORT = SORTIE / f"{NOM}.Report"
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
    ("Ventes", "Évolution vs N-1 %", "IF ( HASONEVALUE ( dim_date[annee] ), DIVIDE ( [CA Sell-out] - [CA Sell-out N-1], [CA Sell-out N-1] ) )", PCT,
     "Croissance du CA Sell-out par rapport à N-1. Vide sur plusieurs années : la première n'a pas de N-1."),
    ("Ventes", "CA Sell-out YTD", "TOTALYTD ( [CA Sell-out], dim_date[date] )", FCFA,
     "CA Sell-out cumulé depuis le 1er janvier."),
    ("Ventes", "Objectif CA",
     "VAR DernierMois = [Dernier mois de ventes]\n"
     "RETURN CALCULATE ( SUM ( fct_objectifs[objectif_ca] ), KEEPFILTERS ( dim_date[date] <= DernierMois ) )", FCFA,
     "Objectif de la finance, limité aux mois déjà chargés. N'existe pas par zone : à lire par pays ou produit."),
    ("Ventes", "Réalisation objectif %", "IF ( NOT ISFILTERED ( dim_localite[nom_zone] ), DIVIDE ( [CA Sell-out], [Objectif CA] ) )", PCT,
     "CA Sell-out / Objectif CA. Vide par zone : la finance ne fixe pas d'objectif par zone."),
    ("Ventes", "Écart vs objectif", "IF ( NOT ISFILTERED ( dim_localite[nom_zone] ), [CA Sell-out] - [Objectif CA] )", FCFA, "CA Sell-out moins l'objectif."),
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
    ("Stocks", "Couverture de stock (mois)", "IF ( NOT ISFILTERED ( dim_localite[nom_zone] ), DIVIDE ( [Stock fin (Qté)], [Ventes moyennes 3 mois (Qté)] ) )", DEC1,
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
    for dossier, nom, dax, fmt, desc, *categorie in MESURES + design.MESURES_DESIGN:
        l.append(f"\t/// {desc}")
        if "\n" in dax:
            l.append(f"\tmeasure {q(nom)} = ```")
            l += [f"\t\t\t{x}" for x in dax.split("\n")]
            l.append("\t\t\t```")
        else:
            l.append(f"\tmeasure {q(nom)} = {dax}")
        if fmt:
            l.append(f"\t\tformatString: {fmt}")
        l.append(f"\t\tdisplayFolder: {dossier}")
        l.append(f"\t\tlineageTag: {guid('mesure', nom)}")
        if categorie:
            l.append(f"\t\tdataCategory: {categorie[0]}")
        l.append("")
    l += ["\tcolumn Colonne", "\t\tdataType: string", "\t\tisHidden", f"\t\tlineageTag: {guid('col', 'Mesures', 'Colonne')}",
          "\t\tsummarizeBy: none", "\t\tisNameInferred", "\t\tsourceColumn: [Colonne]", "",
          "\t\tannotation SummarizationSetBy = Automatic", "",
          "\tpartition Mesures = calculated", "\t\tmode: import", '\t\tsource = ROW ( "Colonne", "" )', "",
          "\tannotation PBI_Id = " + nom_court("mesures-id"), ""]
    return "\n".join(l)


def tmdl_indicateur() -> str:
    """Table déconnectée : les boutons CA / Boîtes / Visites."""
    lignes = ", ".join(f'{{"{n}", {i}}}' for i, n in enumerate(design.INDICATEURS))
    return "\n".join([
        "/// Sélecteur de l'indicateur affiché (table sans relation).", "table Indicateur", f"\tlineageTag: {guid('table', 'Indicateur')}", "",
        "\tcolumn Indicateur", "\t\tdataType: string", f"\t\tlineageTag: {guid('col', 'Indicateur', 'Indicateur')}", "\t\tsummarizeBy: none",
        "\t\tisNameInferred", "\t\tsourceColumn: [Indicateur]", "\t\tsortByColumn: Ordre", "",
        "\tcolumn Ordre", "\t\tdataType: int64", "\t\tisHidden", "\t\tformatString: 0", f"\t\tlineageTag: {guid('col', 'Indicateur', 'Ordre')}",
        "\t\tsummarizeBy: none", "\t\tisNameInferred", "\t\tsourceColumn: [Ordre]", "",
        "\tpartition Indicateur = calculated", "\t\tmode: import",
        f'\t\tsource = DATATABLE ( "Indicateur", STRING, "Ordre", INTEGER, {{ {lignes} }} )', ""])


def tmdl_axe() -> str:
    """Paramètre de champ : l'utilisateur choisit l'axe d'analyse (pays, zone, classe, produit)."""
    lignes = ", ".join(f"(\"{n}\", NAMEOF ( '{t}'[{c}] ), {i})" for i, (n, t, c) in enumerate(design.AXES))
    return "\n".join([
        "/// Paramètre de champ : axe d'analyse choisi par l'utilisateur.", "table Axe", f"\tlineageTag: {guid('table', 'Axe')}", "",
        "\tcolumn Axe", "\t\tdataType: string", f"\t\tlineageTag: {guid('col', 'Axe', 'Axe')}", "\t\tsummarizeBy: none", "\t\tsourceColumn: [Value1]",
        "\t\tsortByColumn: 'Axe Ordre'", "", "\t\trelatedColumnDetails", "\t\t\tgroupByColumn: 'Axe Champs'", "",
        "\tcolumn 'Axe Champs'", "\t\tdataType: string", "\t\tisHidden", f"\t\tlineageTag: {guid('col', 'Axe', 'Champs')}", "\t\tsummarizeBy: none",
        "\t\tsourceColumn: [Value2]", "\t\tsortByColumn: 'Axe Ordre'", "", "\t\textendedProperty ParameterMetadata =", "\t\t\t\t{",
        '\t\t\t\t  "version": 3,', '\t\t\t\t  "kind": 2', "\t\t\t\t}", "",
        "\tcolumn 'Axe Ordre'", "\t\tdataType: int64", "\t\tisHidden", "\t\tformatString: 0", f"\t\tlineageTag: {guid('col', 'Axe', 'Ordre')}", "\t\tsummarizeBy: none",
        "\t\tsourceColumn: [Value3]", "", "\tpartition Axe = calculated", "\t\tmode: import", f"\t\tsource = {{ {lignes} }}", ""])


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
    ordre = ["Mesures", "Indicateur", "Axe"] + list(TABLES)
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
    (d / "tables" / "Indicateur.tmdl").write_text(tmdl_indicateur(), encoding="utf-8")
    (d / "tables" / "Axe.tmdl").write_text(tmdl_axe(), encoding="utf-8")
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
def ecrire_page(dossier: Path, page):
    ecrire_json(dossier / "page.json", {
        "$schema": f"{SCHEMA}/item/report/definition/page/2.1.0/schema.json", "name": nom_court("page", page.cle), "displayName": page.titre,
        "displayOption": "ActualSize" if page.cle == "bulle" else "FitToPage", "height": page.h, "width": page.l, **page.meta})
    for n, (vis, x, y, w, h, *filtres) in enumerate(page.v, 1):
        nom = nom_court("visuel", page.cle, str(n))
        contenu = {"$schema": f"{SCHEMA}/item/report/definition/visualContainer/2.4.0/schema.json", "name": nom,
                   "position": {"x": round(x, 1), "y": y, "z": n * 1000, "width": round(w, 1), "height": h, "tabOrder": n * 1000}, "visual": vis}
        if filtres:
            contenu["filterConfig"] = {"filters": filtres[0]}
        ecrire_json(dossier / "visuals" / nom / "visual.json", contenu)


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
                                          "type": "SharedResources"},
                            "customTheme": {"name": "AtlantisNuit.json", "reportVersionAtImport": {"visual": "2.4.0", "report": "3.0.0", "page": "2.1.0"},
                                            "type": "RegisteredResources"}},
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources",
                              "items": [{"name": THEME, "path": f"BaseThemes/{THEME}.json", "type": "BaseTheme"}]},
                             {"name": "RegisteredResources", "type": "RegisteredResources",
                              "items": [{"name": "AtlantisNuit.json", "path": "AtlantisNuit.json", "type": "CustomTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True,
                     "allowChangeFilterTypes": True, "useEnhancedTooltips": True},
    })
    ecrire_json(RAPPORT / "StaticResources" / "RegisteredResources" / "AtlantisNuit.json", design.theme())
    liste = design.pages(lambda cle: nom_court("page", cle))
    ecrire_json(d / "pages" / "pages.json", {"$schema": f"{SCHEMA}/item/report/definition/pagesMetadata/1.0.0/schema.json",
                                             "pageOrder": [nom_court("page", p.cle) for p in liste],
                                             "activePageName": nom_court("page", os.environ.get("ATLANTIS_PAGE", liste[0].cle))})
    for page in liste:
        ecrire_page(d / "pages" / nom_court("page", page.cle), page)


def ecrire_json(chemin: Path, obj):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    construire_modele()
    construire_rapport()
    ecrire_json(SORTIE / f"{NOM}.pbip", {"$schema": f"{SCHEMA}/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                                      "artifacts": [{"report": {"path": f"{NOM}.Report"}}],
                                      "settings": {"enableAutoRecovery": True}})
    print(f"Projet Power BI écrit : {SORTIE / (NOM + '.pbip')}")
    print(f"Source des données (paramètre DossierDonnees) : {DOSSIER_GOLD}")


if __name__ == "__main__":
    main()
