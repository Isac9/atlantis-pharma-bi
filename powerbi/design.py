"""Design du rapport : thème sombre, mesures d'affichage (SVG, textes dynamiques), sélecteurs et pages.

Tout est natif Power BI (aucun visuel payant). construire_pbip.py importe ce module.
"""
from __future__ import annotations

# --- Palette ------------------------------------------------------------------------------------
FOND, PANNEAU, SURVOL, BORD = "#0A0B0E", "#121419", "#1B1E25", "#24272F"
TEXTE, GRIS, GRIS2 = "#F2F3F5", "#9299A6", "#4A505C"
AMBRE, BLEU, VERT, ROUGE = "#FFC53D", "#6EA8FE", "#3DD68C", "#FF6B70"
POLICE, POLICE_B = "Segoe UI", "Segoe UI Semibold"
LARGEUR, HAUTEUR = 1440, 810


def _c(h):
    return {"solid": {"color": h}}


def theme() -> dict:
    bouton_fond = [{"show": True}, {"$id": "default", "fillColor": _c(PANNEAU), "transparency": 0},
                   {"$id": "interaction:hover", "fillColor": _c(SURVOL)}, {"$id": "interaction:press", "fillColor": _c(BORD)},
                   {"$id": "selection:selected", "fillColor": _c("#2A2411")}]
    nu = {"background": [{"show": False}], "border": [{"show": False}], "title": [{"show": False}], "subTitle": [{"show": False}],
          "visualHeader": [{"show": False}], "padding": [{"left": 0, "right": 0, "top": 0, "bottom": 0}]}
    return {
        "name": "Atlantis Nuit",
        "dataColors": [AMBRE, BLEU, VERT, "#B69CFF", "#4CC9E0", ROUGE, "#F59E6C", GRIS],
        "foreground": TEXTE, "foregroundNeutralSecondary": GRIS, "foregroundNeutralTertiary": GRIS2,
        "foregroundNeutralLight": GRIS, "background": PANNEAU, "backgroundLight": BORD, "backgroundNeutral": SURVOL,
        "backgroundDark": BORD, "tableAccent": AMBRE, "shapeStroke": BORD, "disabledText": GRIS2,
        "good": VERT, "neutral": AMBRE, "bad": ROUGE, "maximum": AMBRE, "center": "#6B5520", "minimum": PANNEAU, "null": GRIS2,
        "hyperlink": BLEU, "visitedHyperlink": BLEU,
        "textClasses": {"callout": {"fontSize": 22, "fontFace": POLICE_B, "color": TEXTE},
                        "title": {"fontSize": 10, "fontFace": POLICE_B, "color": TEXTE},
                        "header": {"fontSize": 10, "fontFace": POLICE_B, "color": TEXTE},
                        "label": {"fontSize": 9, "fontFace": POLICE, "color": GRIS}},
        "visualStyles": {
            "*": {"*": {
                "background": [{"show": True, "color": _c(PANNEAU), "transparency": 0}],
                "border": [{"show": True, "color": _c(BORD), "radius": 8, "width": 1}],
                "dropShadow": [{"show": False}],
                "title": [{"show": True, "fontColor": _c(TEXTE), "fontSize": 10, "fontFamily": POLICE_B, "titleWrap": False}],
                "subTitle": [{"show": False, "fontColor": _c(GRIS), "fontSize": 9, "fontFamily": POLICE}],
                "padding": [{"left": 16, "right": 16, "top": 12, "bottom": 10}],
                "spacing": [{"customizeSpacing": True, "spaceBelowTitle": 6, "spaceBelowSubTitle": 8, "verticalSpacing": 2,
                             "spaceBelowTitleArea": 4}],
                "visualHeader": [{"show": True, "background": _c(PANNEAU), "border": _c(PANNEAU), "foreground": _c(GRIS),
                                  "transparency": 0}],
                "visualTooltip": [{"background": _c(SURVOL), "titleFontColor": _c(GRIS), "valueFontColor": _c(TEXTE)}],
                "categoryAxis": [{"showAxisTitle": False, "labelColor": _c(GRIS), "fontSize": 9, "gridlineShow": False,
                                  "gridlineColor": _c(BORD)}],
                "valueAxis": [{"showAxisTitle": False, "labelColor": _c(GRIS), "fontSize": 9, "gridlineShow": True,
                               "gridlineColor": _c("#1D2027"), "gridlineStyle": "solid"}],
                "legend": [{"show": True, "position": "TopRight", "showTitle": False, "labelColor": _c(GRIS), "fontSize": 9}],
                "labels": [{"color": _c(TEXTE), "fontSize": 9}],
                "outspacePane": [{"backgroundColor": _c(PANNEAU), "foregroundColor": _c(TEXTE), "borderColor": _c(BORD)}],
                "filterCard": [{"$id": "Applied", "backgroundColor": _c(SURVOL), "foregroundColor": _c(TEXTE), "borderColor": _c(BORD)},
                               {"$id": "Available", "backgroundColor": _c(PANNEAU), "foregroundColor": _c(TEXTE), "borderColor": _c(BORD)}],
            }},
            "page": {"*": {"background": [{"color": _c(FOND), "transparency": 0}], "outspace": [{"color": _c(FOND), "transparency": 0}]}},
            "lineChart": {"*": {"lineStyles": [{"strokeWidth": 2, "lineChartType": "smooth", "showMarker": False}]}},
            "clusteredBarChart": {"*": {"categoryAxis": [{"innerPadding": 45, "gridlineShow": False, "labelColor": _c(GRIS), "fontSize": 9}],
                                        "valueAxis": [{"show": False, "gridlineShow": False}],
                                        "labels": [{"show": True, "color": _c(TEXTE), "fontSize": 9}]}},
            "cardVisual": {"*": {
                "layout": [{"$id": "default", "cellPadding": 0, "paddingUniform": 0, "backgroundShow": False}],
                "outline": [{"$id": "default", "show": False}], "borderCustom": [{"$id": "default", "show": False}],
                "fillCustom": [{"$id": "default", "fillColor": _c(FOND), "transparency": 100}], "label": [{"$id": "default", "show": False}],
                "value": [{"$id": "default", "fontColor": _c(TEXTE), "fontSize": 11, "fontFamily": POLICE_B}],
                "background": [{"show": False}], "border": [{"show": False}], "title": [{"show": False}],
                "padding": [{"left": 0, "right": 0, "top": 0, "bottom": 0}], "visualHeader": [{"show": False}]}},
            "textbox": {"*": nu}, "shape": {"*": nu}, "image": {"*": nu},
            "advancedSlicerVisual": {"*": {
                **nu,
                "fillCustom": bouton_fond,
                "outline": [{"$id": "default", "show": True, "lineColor": _c(BORD), "weight": 1},
                            {"$id": "interaction:hover", "lineColor": _c(GRIS2)},
                            {"$id": "selection:selected", "show": True, "lineColor": _c(AMBRE), "weight": 1}],
                "value": [{"$id": "default", "fontColor": _c(GRIS), "fontSize": 9, "fontFamily": POLICE_B, "horizontalAlignment": "center"},
                          {"$id": "interaction:hover", "fontColor": _c(TEXTE)}, {"$id": "selection:selected", "fontColor": _c(AMBRE)}],
                "padding": [{"left": 0, "right": 0, "top": 0, "bottom": 0}, {"$id": "default", "paddingSelection": "Custom", "leftMargin": 4, "rightMargin": 4, "topMargin": 2, "bottomMargin": 2}],
                "selectionIcon": [{"$id": "default", "show": False}],
                "shapeCustomRectangle": [{"$id": "default", "tileShape": "rectangleRoundedByPixel", "rectangleRoundedCurve": 6}]}},
            "pageNavigator": {"*": {
                **nu,
                "fill": [{"show": True}, {"$id": "default", "fillColor": _c(FOND), "transparency": 100},
                         {"$id": "hover", "fillColor": _c(SURVOL), "transparency": 0}, {"$id": "press", "fillColor": _c(BORD), "transparency": 0},
                         {"$id": "selected", "fillColor": _c(PANNEAU), "transparency": 0}],
                "outline": [{"show": False}],
                "text": [{"$id": "default", "fontColor": _c(GRIS), "fontSize": 10, "fontFamily": POLICE},
                         {"$id": "hover", "fontColor": _c(TEXTE)}, {"$id": "press", "fontColor": _c(TEXTE)},
                         {"$id": "selected", "fontColor": _c(TEXTE), "fontSize": 10, "fontFamily": POLICE_B}],
                "accentBar": [{"show": False}, {"$id": "selected", "show": True, "position": "Bottom", "weight": 2, "color": _c(AMBRE)}],
                "layout": [{"orientation": 2, "rowCount": 1, "columnCount": 7, "cellPadding": 4}]}},
            "actionButton": {"*": {
                **nu,
                "fill": [{"show": True}, {"$id": "default", "fillColor": _c(PANNEAU), "transparency": 0}, {"$id": "hover", "fillColor": _c(SURVOL), "transparency": 0}],
                "outline": [{"show": True}, {"$id": "default", "lineColor": _c(BORD), "weight": 1}, {"$id": "hover", "lineColor": _c(GRIS2), "weight": 1}],
                "text": [{"$id": "default", "fontColor": _c(GRIS), "fontSize": 9, "fontFamily": POLICE_B}, {"$id": "hover", "fontColor": _c(TEXTE)}]}},
            "tableEx": {"*": {
                "actionButtonSection": [{"show": False}],
                "grid": [{"rowPadding": 5, "gridHorizontal": True, "gridHorizontalColor": _c("#1D2027"), "gridHorizontalWeight": 1,
                          "gridVertical": False, "outlineColor": _c(BORD), "outlineWeight": 1}],
                "columnHeaders": [{"fontColor": _c(GRIS), "backColor": _c(PANNEAU), "fontSize": 9, "fontFamily": POLICE, "wordWrap": True}],
                "values": [{"fontColorPrimary": _c(TEXTE), "fontColorSecondary": _c(TEXTE), "backColorPrimary": _c(PANNEAU),
                            "backColorSecondary": _c(PANNEAU), "fontSize": 9, "fontFamily": POLICE}],
                "total": [{"fontColor": _c(TEXTE), "backColor": _c(PANNEAU), "fontSize": 9, "fontFamily": POLICE_B}]}},
            "pivotTable": {"*": {
                "actionButtonSection": [{"show": False}],
                "grid": [{"rowPadding": 5, "gridHorizontal": True, "gridHorizontalColor": _c(PANNEAU), "gridVertical": True,
                          "gridVerticalColor": _c(PANNEAU), "outlineColor": _c(BORD)}],
                "columnHeaders": [{"fontColor": _c(GRIS), "backColor": _c(PANNEAU), "fontSize": 9}],
                "rowHeaders": [{"fontColor": _c(TEXTE), "backColor": _c(PANNEAU), "fontSize": 9, "showExpandCollapseButtons": True}],
                "values": [{"fontColorPrimary": _c(TEXTE), "fontColorSecondary": _c(TEXTE), "backColorPrimary": _c(PANNEAU),
                            "backColorSecondary": _c(PANNEAU), "fontSize": 9}],
                "subTotals": [{"rowSubtotals": False, "columnSubtotals": False}]}},
            "decompositionTreeVisual": {"*": {
                "tree": [{"effectiveMinBarWidth": 120, "barFillColor": _c(AMBRE), "barBackgroundColor": _c(BORD), "connectorDefaultColor": _c(BORD)}],
                "categoryLabels": [{"categoryLabelFontColor": _c(TEXTE)}], "dataLabels": [{"dataLabelFontColor": _c(GRIS)}],
                "levelHeader": [{"levelTitleFontColor": _c(TEXTE), "levelHeaderBackgroundColor": _c(SURVOL), "levelSubtitleFontColor": _c(GRIS)}]}},
            "scatterChart": {"*": {"bubbles": [{"bubbleSize": -5}], "categoryAxis": [{"showAxisTitle": True, "titleColor": _c(GRIS), "titleFontSize": 9, "labelColor": _c(GRIS), "gridlineShow": True, "gridlineColor": _c("#1D2027")}],
                                   "valueAxis": [{"showAxisTitle": True, "titleColor": _c(GRIS), "titleFontSize": 9, "labelColor": _c(GRIS), "gridlineColor": _c("#1D2027")}]}},
        },
    }


# --- Sélecteurs ---------------------------------------------------------------------------------
INDICATEURS = ["CA", "Boîtes", "Visites"]
AXES = [("Zone", "dim_localite", "nom_zone"), ("Pays", "dim_pays", "nom_pays"),
        ("Classe", "dim_produit", "classe_therapeutique"), ("Produit", "dim_produit", "libelle_produit")]


def _svg(l, h, corps):
    return f'"data:image/svg+xml;utf8,<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 {l} {h}\'>" & {corps} & "</svg>"'


def _h(c):
    return c.replace("#", "%23")


def _courbe(mesure, couleur):
    """Mini-courbe SVG des 12 derniers mois du contexte. Coordonnées entières : pas de virgule décimale française."""
    return (
        "VAR Fin = MIN ( MAX ( dim_date[date] ), EOMONTH ( [Dernier mois de ventes], 0 ) )\n"
        "VAR Debut = EOMONTH ( Fin, -12 ) + 1\n"
        "VAR Mois = CALCULATETABLE ( VALUES ( dim_date[debut_mois] ), REMOVEFILTERS ( dim_date ), dim_date[date] >= Debut, dim_date[date] <= Fin )\n"
        f"VAR T = ADDCOLUMNS ( Mois, \"v\", VAR m = dim_date[debut_mois] RETURN CALCULATE ( {mesure}, REMOVEFILTERS ( dim_date ), dim_date[debut_mois] = m ) + 0 )\n"
        "VAR Haut = MAXX ( T, [v] )\nVAR Bas = MINX ( T, [v] )\n"
        "VAR Points = CONCATENATEX ( T, 40 + 92 * DATEDIFF ( Debut, dim_date[debut_mois], MONTH ) & \" \" & ( 260 - INT ( DIVIDE ( 220 * ( [v] - Bas ), Haut - Bas, 110 ) ) ), \" \", dim_date[debut_mois] )\n"
        "VAR Dernier = MAXX ( FILTER ( T, DATEDIFF ( Debut, dim_date[debut_mois], MONTH ) = 11 ), [v] )\n"
        "VAR YFin = 260 - INT ( DIVIDE ( 220 * ( Dernier - Bas ), Haut - Bas, 110 ) )\n"
        f"RETURN IF ( Haut > 0, " + _svg(1120, 300,
            f"\"<polyline fill='none' stroke='{_h(couleur)}' stroke-width='20' stroke-linejoin='round' stroke-linecap='round' points='\" & Points & \"'/>"
            f"<circle cx='1052' cy='\" & YFin & \"' r='32' fill='{_h(TEXTE)}'/>\"") + " )")


def _signe(expr):
    return (f"VAR v = {expr}\nRETURN IF ( ISBLANK ( v ), \"n.d.\", IF ( v >= 0, \"▲ +\", \"▼ −\" ) & "
            "FORMAT ( ABS ( v ), \"0.0 %\", \"fr-FR\" ) & \" vs N-1\" )")


FILTRE_MOIS = "dim_date[date] <= EOMONTH ( [Dernier mois de ventes], 0 )"
A = "Affichage"
IMG = "ImageUrl"
# (dossier, nom, DAX, format ou None pour un texte, description[, catégorie])
MESURES_DESIGN = [
    ("Sélecteur", "Valeur choisie",
     "SWITCH ( SELECTEDVALUE ( Indicateur[Indicateur], \"CA\" ),\n    \"CA\", DIVIDE ( [CA Sell-out], 1000000 ),\n"
     "    \"Boîtes\", DIVIDE ( [Qté Sell-out], 1000 ),\n    \"Visites\", IF ( NOT ISFILTERED ( dim_produit[libelle_produit] ) && NOT ISFILTERED ( dim_produit[classe_therapeutique] ), [Nb pharmacies visitées] ) )", "#,0",
     "Indicateur choisi avec les boutons : CA (M FCFA), boîtes (milliers) ou pharmacies visitées."),
    ("Sélecteur", "Valeur choisie N-1",
     "VAR Dates = FILTER ( VALUES ( dim_date[date] ), dim_date[date] <= EOMONTH ( [Dernier mois de ventes], 0 ) )\n"
     "RETURN CALCULATE ( [Valeur choisie], SAMEPERIODLASTYEAR ( Dates ) )", "#,0",
     "Même indicateur, un an plus tôt, à périmètre égal."),
    ("Sélecteur", "Objectif affiché",
     "IF ( SELECTEDVALUE ( Indicateur[Indicateur], \"CA\" ) = \"CA\", DIVIDE ( [Objectif CA], 1000000 ) )", "#,0",
     "Objectif en M FCFA, affiché seulement quand l'indicateur choisi est le CA."),
    (A, "Contexte",
     "VAR Pays = IF ( ISFILTERED ( dim_pays[nom_pays] ), CONCATENATEX ( VALUES ( dim_pays[nom_pays] ), dim_pays[nom_pays], \", \" ), \"Groupe\" )\n"
     "VAR Fin = MIN ( MAX ( dim_date[date] ), EOMONTH ( [Dernier mois de ventes], 0 ) )\n"
     "RETURN Pays & \"  ·  jusqu'à \" & FORMAT ( Fin, \"mmmm yyyy\", \"fr-FR\" )", None, "Rappel des filtres en cours."),
    (A, "Titre tendance",
     "SWITCH ( SELECTEDVALUE ( Indicateur[Indicateur], \"CA\" ), \"CA\", \"CA sell-out par mois, en M FCFA\", \"Boîtes\", \"Boîtes vendues par mois, en milliers\", \"Pharmacies visitées par mois\" )",
     None, "Titre de la courbe selon l'indicateur."),
    (A, "Titre répartition",
     "VAR i = SWITCH ( SELECTEDVALUE ( Indicateur[Indicateur], \"CA\" ), \"CA\", \"CA (M FCFA)\", \"Boîtes\", \"Boîtes (milliers)\", \"Visites\" )\n"
     "VAR axe = MAX ( Axe[Axe Ordre] )\n"
     "RETURN IF ( i = \"Visites\" && axe >= 2, \"Les visites ne sont pas suivies par produit\", i & \" par \" & SWITCH ( axe, 0, \"zone\", 1, \"pays\", 2, \"classe\", \"produit\" ) )", None, "Titre des barres selon l'indicateur et l'axe."),
    (A, "Texte CA", "FORMAT ( DIVIDE ( [CA Sell-out], 1000000 ), \"#,0\", \"fr-FR\" ) & \" M FCFA\"", None, "CA en toutes lettres."),
    (A, "Texte réalisation", "IF ( ISBLANK ( [Réalisation objectif %] ), \"n.d. par zone\", FORMAT ( [Réalisation objectif %], \"0.0 %\", \"fr-FR\" ) )", None, "Réalisation de l'objectif."),
    (A, "Texte couverture", "IF ( ISBLANK ( [Couverture de stock (mois)] ), \"n.d. par zone\", FORMAT ( [Couverture de stock (mois)], \"0.0\", \"fr-FR\" ) & \" mois\" )", None, "Couverture de stock."),
    (A, "Texte visites", "FORMAT ( [Nb pharmacies visitées], \"#,0\", \"fr-FR\" )", None, "Pharmacies visitées."),
    (A, "Texte stock", "FORMAT ( DIVIDE ( [Stock fin (Valeur)], 1000000 ), \"#,0\", \"fr-FR\" ) & \" M FCFA\"", None, "Valeur du stock."),
    (A, "Texte rupture", "FORMAT ( [Taux de rupture %], \"0.0 %\", \"fr-FR\" )", None, "Taux de rupture."),
    (A, "Texte ratio", "FORMAT ( [Ratio Sell-out / Sell-in], \"0.00\", \"fr-FR\" )", None, "Ratio sell-out / sell-in."),
    (A, "Texte conformité", "FORMAT ( [Taux de conformité %], \"0.0 %\", \"fr-FR\" )", None, "Conformité des contrôles."),
    (A, "Texte échecs", "FORMAT ( [Nb contrôles en échec], \"0\" )", None, "Nombre d'échecs."),
    (A, "Delta CA", _signe("[Évolution vs N-1 %]"), None, "Évolution du CA avec son signe."),
    (A, "Delta objectif",
     "VAR v = DIVIDE ( [Écart vs objectif], 1000000 )\nRETURN IF ( NOT ISBLANK ( v ), IF ( v >= 0, \"▲ +\", \"▼ −\" ) & FORMAT ( ABS ( v ), \"#,0\", \"fr-FR\" ) & \" M FCFA\", \" \" )",
     None, "Écart à l'objectif avec son signe."),
    (A, "Delta visites",
     "VAR Dates = FILTER ( VALUES ( dim_date[date] ), " + FILTRE_MOIS + " )\n"
     "VAR n = CALCULATE ( [Nb pharmacies visitées], SAMEPERIODLASTYEAR ( Dates ) )\n" + _signe("IF ( HASONEVALUE ( dim_date[annee] ), DIVIDE ( [Nb pharmacies visitées] - n, n ) )"),
     None, "Évolution des visites avec son signe."),
    (A, "Produits à risque",
     "COUNTROWS ( FILTER ( VALUES ( dim_produit[code_produit] ), VAR c = [Couverture de stock (mois)] RETURN NOT ISBLANK ( c ) && c < 1 ) ) + 0",
     "0", "Produits dont la couverture de stock est inférieure à 1 mois."),
    (A, "Delta stock", "IF ( ISBLANK ( [Couverture de stock (mois)] ), \" \", [Produits à risque] & \" produits < 1 mois\" )", None, "Alerte de couverture."),
    (A, "Couleur CA", f"IF ( [Évolution vs N-1 %] >= 0, \"{VERT}\", \"{ROUGE}\" )", None, "Couleur selon le signe."),
    (A, "Couleur objectif", f"VAR r = [Réalisation objectif %]\nRETURN IF ( ISBLANK ( r ), \"{GRIS}\", IF ( r >= 1, \"{VERT}\", IF ( r >= 0.9, \"{AMBRE}\", \"{ROUGE}\" ) ) )", None, "Vert dès 100 %, ambre dès 90 %, rouge en dessous."),
    (A, "Couleur stock", f"IF ( [Produits à risque] = 0, \"{VERT}\", \"{AMBRE}\" )", None, "Couleur de l'alerte."),
    (A, "Couleur couverture",
     f"VAR c = [Couverture de stock (mois)]\nRETURN SWITCH ( TRUE (), ISBLANK ( c ), \"{GRIS}\", c < 0.8, \"{ROUGE}\", c < 1, \"{AMBRE}\", \"{VERT}\" )",
     None, "Rouge sous 0,8 mois de stock, ambre sous 1 mois, vert au-delà."),
    (A, "Couleur chaleur",
     "VAR v = [Valeur choisie]\n"
     "VAR T = CALCULATETABLE ( ADDCOLUMNS ( SUMMARIZE ( fct_sell_out, dim_localite[nom_zone], dim_date[debut_mois] ), \"x\", [Valeur choisie] ), ALLSELECTED () )\n"
     "VAR p = DIVIDE ( v - MINX ( T, [x] ), MAXX ( T, [x] ) - MINX ( T, [x] ) )\n"
     "RETURN SWITCH ( TRUE (), ISBLANK ( v ), \"#121419\", p < 0.1, \"#1A1B1E\", p < 0.2, \"#262319\", p < 0.35, \"#3A3219\", p < 0.5, \"#574818\", p < 0.7, \"#7A6217\", \"#A07D18\" )",
     None, "Intensité de la carte de chaleur."),
    (A, "Couleur statut", f"SWITCH ( SELECTEDVALUE ( qualite_controles[statut] ), \"OK\", \"{VERT}\", \"Échec\", \"{ROUGE}\", \"{GRIS}\" )", None, "Couleur du statut."),
    (A, "Fichiers manquants N-1",
     "VAR Dates = FILTER ( VALUES ( dim_date[date] ), dim_date[date] <= EOMONTH ( [Dernier mois de ventes], 0 ) )\n"
     "RETURN CALCULATE ( [Nb contrôles en échec], SAMEPERIODLASTYEAR ( Dates ), qualite_controles[code_controle] = \"C1\" ) + 0", "0",
     "Fichiers de ventes non reçus un an plus tôt : ils gonflent l'évolution."),
    (A, "Lecture",
     "VAR e = [Évolution vs N-1 %]\nVAR r = [Réalisation objectif %]\n"
     "VAR T = ADDCOLUMNS ( VALUES ( dim_pays[nom_pays] ), \"e\", [Évolution vs N-1 %] )\n"
     "VAR Meilleur = MAXX ( TOPN ( 1, T, [e], DESC ), dim_pays[nom_pays] )\n"
     "RETURN IF ( ISBLANK ( e ), \"Pas de comparaison à N-1 sur cette période. Objectif réalisé à \" & FORMAT ( r, \"0 %\", \"fr-FR\" ) & \".\", \"Les ventes \" & IF ( e >= 0, \"progressent de \", \"reculent de \" ) & FORMAT ( ABS ( e ), \"0.0 %\", \"fr-FR\" )\n"
     "    & IF ( ISBLANK ( r ), \".\", \" et l'objectif est réalisé à \" & FORMAT ( r, \"0 %\", \"fr-FR\" ) & \".\" )\n"
     "    & IF ( COUNTROWS ( T ) > 1, \" Meilleure dynamique : \" & Meilleur & \".\", \"\" )\n"
     "    & IF ( [Fichiers manquants N-1] > 0, \" Attention : \" & [Fichiers manquants N-1] & \" fichier de ventes manque en N-1.\", \"\" ) )", None, "Phrase de synthèse qui suit les filtres."),
    (A, "Courbe CA", _courbe("[CA Sell-out]", AMBRE), None, "Mini-courbe du CA sur 12 mois.", IMG),
    (A, "Courbe visites", _courbe("[Nb pharmacies visitées]", BLEU), None, "Mini-courbe des visites sur 12 mois.", IMG),
    (A, "Barre objectif",
     f"VAR r = [Réalisation objectif %]\nVAR l = INT ( MIN ( r, 1.25 ) * 800 )\nVAR c = IF ( r >= 1, \"{_h(VERT)}\", IF ( r >= 0.9, \"{_h(AMBRE)}\", \"{_h(ROUGE)}\" ) )\n"
     "RETURN IF ( NOT ISBLANK ( r ), " + _svg(1120, 300,
        f"\"<rect x='40' y='120' width='1000' height='60' rx='30' fill='{_h(BORD)}'/><rect x='40' y='120' width='\" & l & \"' height='60' rx='30' fill='\" & c & \"'/>"
        f"<rect x='834' y='80' width='12' height='140' fill='{_h(TEXTE)}'/>\"") + " )", None,
     "Barre de réalisation ; le trait blanc marque l'objectif.", IMG),
    (A, "Pastilles stock",
     f"VAR c = [Couverture de stock (mois)]\nVAR n = MIN ( 5, ROUNDUP ( c / 0.4, 0 ) )\nVAR coul = SUBSTITUTE ( [Couleur couverture], \"#\", \"%23\" )\n"
     "RETURN IF ( NOT ISBLANK ( c ), " + _svg(1120, 300,
        "CONCATENATEX ( GENERATESERIES ( 1, 5 ), \"<rect x='\" & ( 40 + 190 * ( [Value] - 1 ) ) & \"' y='80' width='150' height='140' rx='30' fill='\" & IF ( [Value] <= n, coul, \"" + _h(BORD) + "\" ) & \"'/>\", \"\", [Value] )") + " )",
     None, "Cinq pastilles : une pour 0,4 mois de stock.", IMG),
]


# --- Aides PBIR ---------------------------------------------------------------------------------
def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def txt(s):
    return lit("'" + s.replace("'", "''") + "'")


def coul(h):
    return {"solid": {"color": lit(f"'{h}'")}}


def mex(nom):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "Mesures"}}, "Property": nom}}


def coul_mes(nom):
    return {"solid": {"color": {"expr": mex(nom)}}}


def cex(t, c):
    return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}


def m(nom, alias=None):
    p = {"field": mex(nom), "queryRef": f"Mesures.{nom}", "nativeQueryRef": nom}
    return {**p, "displayName": alias} if alias else p


def c(t, col, alias=None):
    p = {"field": cex(t, col), "queryRef": f"{t}.{col}", "nativeQueryRef": col}
    return {**p, "displayName": alias} if alias else p


def obj(_sel=None, **props):
    o = {"properties": {k: (v if isinstance(v, dict) else lit("true" if v is True else "false" if v is False else v)) for k, v in props.items()}}
    return {**o, "selector": _sel} if _sel else o


class Page:
    def __init__(self, cle, titre, l=LARGEUR, h=HAUTEUR, **meta):
        self.cle, self.titre, self.l, self.h, self.meta, self.v = cle, titre, l, h, meta, []

    def add(self, type_, x, y, w, h, roles=None, titre=None, sous=None, objets=None, cont=None, tri=None, sync=None, params=None, bulle=False):
        vis = {"visualType": type_, "drillFilterOtherVisuals": True}
        if roles:
            etat = {r: {"projections": p} for r, p in roles.items()}
            for r, f in (params or {}).items():
                etat[r]["fieldParameters"] = [f]
            vis["query"] = {"queryState": etat}
            if tri:
                vis["query"]["sortDefinition"] = {"sort": [{"field": tri[0]["field"], "direction": tri[1]}]}
        if objets:
            vis["objects"] = objets
        co = dict(cont or {})
        if titre is not None:
            co["title"] = [obj(show=True, text={"expr": mex(titre[1:])} if titre.startswith("=") else txt(titre))]
        if sous:
            co["subTitle"] = [obj(show=True, text={"expr": mex(sous[1:])} if sous.startswith("=") else txt(sous))]
        if bulle:
            co["visualTooltip"] = [obj(show=True, type=txt("Canvas"), section=txt(bulle))]
        if co:
            vis["visualContainerObjects"] = co
        if sync:
            vis["syncGroup"] = {"groupName": sync, "fieldChanges": True, "filterChanges": True}
        self.v.append((vis, x, y, w, h))
        return self

    def texte(self, x, y, w, h, morceaux):
        runs = [{"value": t, "textStyle": {"fontFamily": f, "fontSize": f"{s}pt", "color": k}} for t, f, s, k in morceaux]
        return self.add("textbox", x, y, w, h, objets={"general": [{"properties": {"paragraphs": [{"textRuns": runs}]}}]})

    def carte(self, x, y, w, h, mesure, taille, couleur=TEXTE, police=POLICE_B, droite=False):
        k = coul_mes(couleur[1:]) if couleur.startswith("=") else coul(couleur)
        return self.add("cardVisual", x, y, w, h, {"Data": [m(mesure)]}, objets={
            "value": [obj({"id": "default"}, fontSize=f"{taille}D", fontColor=k, fontFamily=txt(police), horizontalAlignment=txt("right" if droite else "left"))],
            "label": [obj({"id": "default"}, show=False)], "fillCustom": [obj({"id": "default"}, fillColor=coul(FOND), transparency="100D")], "outline": [obj({"id": "default"}, show=False)],
            "layout": [obj({"id": "default"}, backgroundShow=False)]}, cont={"background": [obj(show=False)], "border": [obj(show=False)]})

    def boutons(self, x, y, w, table, col, n, sync, defaut=None, h=30, strict=False):
        ob = {"layout": [obj(rowCount="1L", columnCount=f"{n}L", maxTiles=f"{n}L", cellPadding="6L")]}
        cle = "Axe Champs" if table == "Axe" else col
        if defaut is not None:
            ob["general"] = [{"properties": {"filter": {"filter": {
                "Version": 2, "From": [{"Name": "t", "Entity": table, "Type": 0}],
                "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": cle}}],
                                                "Values": [[{"Literal": {"Value": defaut}}]]}}}]}}}}]
        if strict:
            ob["selection"] = [obj(strictSingleSelect=True)]
        filtre = None
        if (table, col) == ("dim_date", "annee"):
            filtre = [{"name": f"an{self.cle}", "field": cex(table, col), "type": "Advanced", "filter": {
                "Version": 2, "From": [{"Name": "d", "Entity": "dim_date", "Type": 0}],
                "Where": [{"Condition": {"Comparison": {"ComparisonKind": 2, "Left": {"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "annee"}},
                                                        "Right": {"Literal": {"Value": "2024L"}}}}}]}}]
        self.add("advancedSlicerVisual", x, y, w, h, {"Values": [c(table, col)]}, objets=ob, sync=sync)
        if filtre:
            self.v[-1] = self.v[-1] + (filtre,)
        return self

    def entete(self, pays=True, annee=True):
        self.texte(28, 16, 250, 34, [("ATLANTIS", POLICE_B, 14, TEXTE), ("  //  ", POLICE, 12, AMBRE), ("PILOTAGE", POLICE, 10, GRIS)])
        self.add("pageNavigator", 290, 14, 1122, 36, objets={
            "pages": [obj(showHiddenPages=False, showTooltipPages=False)], "layout": [obj(orientation="2D", rowCount="1L", columnCount="7L", cellPadding="4L")]})
        self.carte(28, 70, 560, 34, "Contexte", 13)
        if annee:
            self.boutons(690, 72, 210, "dim_date", "annee", 3, "annee", "2026L")
        if pays:
            self.boutons(916, 72, 370, "dim_pays", "nom_pays", 3, "pays")
        self.add("actionButton", 1302, 72, 110, 30, objets={
            "icon": [obj(show=False)], "text": [obj(show=True), obj({"id": "default"}, text=txt("Réinitialiser"))]},
            cont={"visualLink": [obj(show=True, type=txt("ClearAllSlicers"))]})
        return self

    def kpi(self, x, y, w, titre, texte, mesure, delta=None, couleur=None, trait=AMBRE, h=148):
        """Carte : titre, grande valeur, écart coloré et courbe mensuelle dans un seul panneau."""
        self.add("lineChart", x, y, w, h, {"Category": [c("dim_date", "mois_annee", "Mois")], "Y": [m(mesure)]}, titre, "=" + texte,
                 objets={"categoryAxis": [obj(show=False)], "valueAxis": [obj(show=False, gridlineShow=False)], "legend": [obj(show=False)],
                         "lineStyles": [obj(areaShow=True, strokeWidth="2L")],
                         "dataPoint": [obj({"metadata": f"Mesures.{mesure}"}, fill=coul(trait))]},
                 cont={"title": [obj(show=True, text=txt(titre), fontColor=coul(GRIS), fontSize="9D", fontFamily=txt(POLICE))]})
        co = self.v[-1][0]["visualContainerObjects"]
        co["title"] = [obj(show=True, text=txt(titre), fontColor=coul(GRIS), fontSize="9D", fontFamily=txt(POLICE))]
        co["subTitle"] = [obj(show=True, text={"expr": mex(texte)}, fontColor=coul(TEXTE), fontSize="18D", fontFamily=txt(POLICE_B))]
        if delta:
            self.carte(x + w - 186, y + 12, 170, 22, delta, 9, couleur or TEXTE, droite=True)
        return self

    def tableau(self, x, y, w, h, champs, titre, sous=None, tri=None, images=(), largeurs=None, couleurs=None, total=False, bulle=False, hauteur_image=22):
        ob = {"grid": [obj(imageHeight=f"{hauteur_image}D", imageWidth=f"{round(hauteur_image * 3.73)}D")] if images else [obj(rowPadding="5D")], "total": [obj(totals=total)]}
        if largeurs:
            ob["columnWidth"] = [obj({"metadata": k}, value=f"{v}D") for k, v in largeurs.items()]
        if couleurs:
            ob["values"] = [obj({"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": k}, fontColor=coul_mes(v)) for k, v in couleurs.items()]
        return self.add("tableEx", x, y, w, h, {"Values": champs}, titre, sous, ob, tri=tri, bulle=bulle)


AN = {"parameterExpr": cex("Axe", "Axe"), "index": 0, "length": 1}


def pages(nom_page) -> list[Page]:
    bulle, P = nom_page("bulle"), []
    G, W = 28, 1384          # marge gauche, largeur utile
    q4 = (W - 3 * 12) / 4
    mois = lambda: c("dim_date", "mois_annee", "Mois")
    X = lambda i: G + i * (q4 + 12)

    # 1. Synthèse
    p = Page("synthese", "Synthèse").entete()
    p.kpi(X(0), 118, q4, "CA sell-out", "Texte CA", "CA Sell-out", "Delta CA", "=Couleur CA")
    p.kpi(X(1), 118, q4, "Réalisation de l'objectif", "Texte réalisation", "Réalisation objectif %", "Delta objectif", "=Couleur objectif", VERT)
    p.kpi(X(2), 118, q4, "Couverture de stock", "Texte couverture", "Couverture de stock (mois)", "Delta stock", "=Couleur stock", BLEU)
    p.kpi(X(3), 118, q4, "Pharmacies visitées", "Texte visites", "Nb pharmacies visitées", "Delta visites", GRIS, "#B69CFF")
    p.add("lineChart", G, 278, 860, 262, {"Category": [mois()], "Y": [m("Valeur choisie", "Réalisé"), m("Objectif affiché", "Objectif"), m("Valeur choisie N-1", "N-1")]},
          "=Titre tendance", "=Lecture", objets={
              "legend": [obj(show=True, position=txt("Bottom"))],
              "lineStyles": [obj(strokeWidth="2L", areaShow=False), obj({"metadata": "Mesures.Valeur choisie"}, strokeWidth="3L", areaShow=True),
                             obj({"metadata": "Mesures.Objectif affiché"}, lineStyle=txt("dashed"), strokeWidth="2L"),
                             obj({"metadata": "Mesures.Valeur choisie N-1"}, lineStyle=txt("dotted"), strokeWidth="2L")],
              "dataPoint": [obj({"metadata": "Mesures.Valeur choisie"}, fill=coul(AMBRE)), obj({"metadata": "Mesures.Objectif affiché"}, fill=coul(BLEU)),
                            obj({"metadata": "Mesures.Valeur choisie N-1"}, fill=coul(GRIS2))]})
    p.boutons(G + 610, 285, 234, "Indicateur", "Indicateur", 3, "indicateur", "'CA'", 24, True)
    p.add("clusteredBarChart", 900, 278, 512, 262, {"Category": [c("dim_localite", "nom_zone", "Zone")], "Y": [m("Valeur choisie", "Valeur")]},
          "=Titre répartition", objets={"dataPoint": [obj(defaultColor=coul(AMBRE), fill=coul(AMBRE))]},
          tri=(m("Valeur choisie"), "Descending"), params={"Category": AN}, bulle=bulle)
    p.boutons(1152, 285, 244, "Axe", "Axe", 4, "axe", "'''dim_localite''[nom_zone]'", 24, True)
    p.tableau(G, 552, 860, 232, [c("dim_pays", "nom_pays", "Filiale"), m("CA Sell-out", "CA (FCFA)"), m("Évolution vs N-1 %", "vs N-1"), m("Courbe CA", "12 mois"),
                                 m("Barre objectif", "Objectif"), m("Réalisation objectif %", "Réalisé"), m("Pastilles stock", "Stock"), m("Couverture de stock (mois)", "Mois")],
              "Filiales", tri=(m("CA Sell-out"), "Descending"), images=True, hauteur_image=27,
              largeurs={"dim_pays.nom_pays": 125, "Mesures.CA Sell-out": 115, "Mesures.Évolution vs N-1 %": 80, "Mesures.Courbe CA": 125, "Mesures.Barre objectif": 125, "Mesures.Réalisation objectif %": 80, "Mesures.Pastilles stock": 115, "Mesures.Couverture de stock (mois)": 55}, couleurs={"Mesures.Évolution vs N-1 %": "Couleur CA", "Mesures.Réalisation objectif %": "Couleur objectif", "Mesures.Couverture de stock (mois)": "Couleur couverture"})
    p.tableau(900, 552, 512, 232, [c("dim_produit", "libelle_produit", "Produit"), m("Pastilles stock", "Stock"), m("Couverture de stock (mois)", "Mois")],
              "Stocks à surveiller", tri=(m("Couverture de stock (mois)"), "Ascending"), images=True, hauteur_image=16,
              largeurs={"dim_produit.libelle_produit": 290, "Mesures.Pastilles stock": 110, "Mesures.Couverture de stock (mois)": 60}, couleurs={"Mesures.Couverture de stock (mois)": "Couleur couverture"}, bulle=bulle)
    P.append(p)

    # 2. Ventes
    p = Page("ventes", "Ventes").entete()
    p.add("pivotTable", G, 118, 800, 666, {"Rows": [c("dim_localite", "nom_zone", "Zone")], "Columns": [mois()], "Values": [m("Valeur choisie", "Valeur")]},
          "=Titre tendance", "Par zone. Plus la case est claire, plus la valeur est élevée.", objets={
              "values": [obj({"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": "Mesures.Valeur choisie"}, backColor=coul_mes("Couleur chaleur"))],
              "grid": [obj(rowPadding="5D")],
              "columnWidth": [obj({"metadata": "Mesures.Valeur choisie"}, value="50D"), obj({"metadata": "dim_localite.nom_zone"}, value="152D")]})
    p.boutons(G + 550, 128, 234, "Indicateur", "Indicateur", 3, "indicateur", "'CA'", 26, True)
    p.add("clusteredBarChart", 840, 118, 572, 250, {"Category": [c("dim_produit", "classe_therapeutique", "Classe")], "Y": [m("Réalisation objectif %", "Réalisation")]},
          "Réalisation de l'objectif par classe", objets={"dataPoint": [obj(fill=coul(VERT))]}, tri=(m("Réalisation objectif %"), "Descending"))
    p.tableau(840, 380, 572, 404, [c("dim_produit", "libelle_produit", "Produit"), m("CA Sell-out", "CA (FCFA)"), m("Évolution vs N-1 %", "vs N-1"), m("Courbe CA", "12 mois")],
              "Performance par produit", "Clic droit sur un produit, puis Extraire (Drill through), pour ouvrir sa fiche.", tri=(m("CA Sell-out"), "Descending"), images=True, hauteur_image=20,
              largeurs={"dim_produit.libelle_produit": 255, "Mesures.CA Sell-out": 100, "Mesures.Évolution vs N-1 %": 70, "Mesures.Courbe CA": 90}, couleurs={"Mesures.Évolution vs N-1 %": "Couleur CA"}, bulle=bulle)
    P.append(p)

    # 3. Explorer
    p = Page("explorer", "Explorer").entete()
    p.add("decompositionTreeVisual", G, 118, W, 666, {"Analyze": [m("CA Sell-out")], "ExplainBy": [
          {**c(t, k, nom), "active": n < 3} for n, (t, k, nom) in enumerate([("dim_pays", "nom_pays", "Pays"), ("dim_produit", "classe_therapeutique", "Classe"),
          ("dim_produit", "libelle_produit", "Produit"), ("dim_localite", "nom_zone", "Zone"), ("dim_grossiste", "nom_grossiste", "Grossiste")])]},
          "D'où vient le chiffre d'affaires ?", "Cliquez sur une barre pour suivre une autre branche, sur + pour ajouter un niveau, sur × pour en retirer un.",
          objets={"tree": [obj(effectiveBarsPerLevel="8L")]}, tri=(m("CA Sell-out"), "Descending"))
    niveaux = [("dim_pays", "nom_pays", "Côte d'Ivoire"), ("dim_produit", "classe_therapeutique", "Antipaludéens"), ("dim_produit", "libelle_produit", None),
               ("dim_localite", "nom_zone", None), ("dim_grossiste", "nom_grossiste", None)]
    racine = {}
    for _, _, v in reversed(niveaux[:2]):   # branche déjà ouverte à l'arrivée sur la page
        racine = {"children": [{"identityValues": [txt(v)["expr"]], "isToggled": True, **racine}]}
    p.v[-1][0]["expansionStates"] = [{"roles": ["ExplainBy"], "root": racine, "levels": [
        {"queryRefs": [f"{t}.{k}"], "isCollapsed": True, **({"identityKeys": [cex(t, k)]} if v else {}), **({"isPinned": True} if n < 3 else {})}
        for n, (t, k, v) in enumerate(niveaux)]}]
    P.append(p)

    # 4. Stocks
    p = Page("stocks", "Stocks").entete()
    p.kpi(X(0), 118, q4, "Valeur du stock", "Texte stock", "Stock fin (Valeur)")
    p.kpi(X(1), 118, q4, "Couverture", "Texte couverture", "Couverture de stock (mois)", "Delta stock", "=Couleur stock", BLEU)
    p.kpi(X(2), 118, q4, "Taux de rupture", "Texte rupture", "Taux de rupture %", trait=ROUGE)
    p.kpi(X(3), 118, q4, "Ratio sell-out / sell-in", "Texte ratio", "Ratio Sell-out / Sell-in", trait=VERT)
    p.add("lineChart", G, 278, 686, 506, {"Category": [mois()], "Y": [m("Qté Sell-in", "Livré par le labo"), m("Qté Sell-out", "Revendu par les grossistes")]},
          "Boîtes livrées et revendues", "Quand le livré passe sous le revendu, le stock des grossistes baisse.", objets={
              "legend": [obj(show=True, position=txt("Bottom"))], "lineStyles": [obj(strokeWidth="2L")],
              "dataPoint": [obj({"metadata": "Mesures.Qté Sell-in"}, fill=coul(BLEU)), obj({"metadata": "Mesures.Qté Sell-out"}, fill=coul(AMBRE))]})
    p.tableau(726, 278, 686, 216, [c("dim_grossiste", "nom_grossiste", "Grossiste"), m("Stock fin (Qté)", "Stock"), m("Ventes moyennes 3 mois (Qté)", "Ventes / mois"),
                                   m("Pastilles stock", "Couverture"), m("Couverture de stock (mois)", "Mois"), m("Taux de rupture %", "Rupture")],
              "Par grossiste", images=True, hauteur_image=20, largeurs={"dim_grossiste.nom_grossiste": 170, "Mesures.Stock fin (Qté)": 75, "Mesures.Ventes moyennes 3 mois (Qté)": 100, "Mesures.Pastilles stock": 105, "Mesures.Couverture de stock (mois)": 55, "Mesures.Taux de rupture %": 85}, couleurs={"Mesures.Couverture de stock (mois)": "Couleur couverture"})
    p.tableau(726, 506, 686, 278, [c("dim_produit", "libelle_produit", "Produit"), m("Stock fin (Qté)", "Stock"), m("Ventes moyennes 3 mois (Qté)", "Ventes / mois"),
                                   m("Pastilles stock", "Couverture"), m("Couverture de stock (mois)", "Mois")],
              "Par produit, du plus tendu au plus couvert", tri=(m("Couverture de stock (mois)"), "Ascending"), images=True, hauteur_image=18,
              largeurs={"dim_produit.libelle_produit": 270, "Mesures.Stock fin (Qté)": 75, "Mesures.Ventes moyennes 3 mois (Qté)": 100, "Mesures.Pastilles stock": 105, "Mesures.Couverture de stock (mois)": 55}, couleurs={"Mesures.Couverture de stock (mois)": "Couleur couverture"}, bulle=bulle)
    P.append(p)

    # 5. Terrain
    p = Page("terrain", "Terrain").entete()
    p.add("scatterChart", G, 118, 860, 400, {"Category": [c("dim_localite", "nom_zone", "Zone")], "Series": [c("dim_pays", "nom_pays", "Pays")],
          "X": [m("Nb pharmacies visitées")], "Y": [m("CA Sell-out")], "Size": [m("Qté Sell-out")]},
          "Effort terrain et ventes par zone", "En haut à gauche : beaucoup de ventes avec peu de visites.", objets={"categoryLabels": [obj(show=True, color=coul(GRIS), fontSize="8D")], "legend": [obj(show=True, position=txt("Bottom"))]})
    p.add("clusteredBarChart", 900, 118, 512, 666, {"Category": [c("dim_delegue", "nom_delegue", "Délégué")], "Y": [m("Nb pharmacies visitées", "Visites")]},
          "Pharmacies visitées par délégué", objets={"dataPoint": [obj(fill=coul("#B69CFF"))]}, tri=(m("Nb pharmacies visitées"), "Descending"))
    p.tableau(G, 530, 860, 254, [c("dim_localite", "nom_zone", "Zone"), m("Nb pharmacies visitées", "Visites"), m("Courbe visites", "Visites, 12 mois"), m("CA Sell-out", "CA (FCFA)"), m("Courbe CA", "CA, 12 mois"), m("Évolution vs N-1 %", "vs N-1")],
              "Zones", tri=(m("Nb pharmacies visitées"), "Descending"), images=True, hauteur_image=18, largeurs={"dim_localite.nom_zone": 200, "Mesures.Nb pharmacies visitées": 90, "Mesures.Courbe visites": 130, "Mesures.CA Sell-out": 130, "Mesures.Courbe CA": 130, "Mesures.Évolution vs N-1 %": 100}, couleurs={"Mesures.Évolution vs N-1 %": "Couleur CA"})
    P.append(p)

    # 6. Qualité
    p = Page("qualite", "Qualité").entete()
    p.kpi(G, 118, 340, "Contrôles réussis", "Texte conformité", "Taux de conformité %", trait=VERT)
    p.kpi(G, 278, 340, "Contrôles en échec", "Texte échecs", "Nb contrôles en échec", trait=ROUGE)
    p.add("clusteredBarChart", G, 438, 340, 346, {"Category": [c("qualite_controles", "code_controle", "Contrôle")], "Y": [m("Nb contrôles en échec", "Échecs")]},
          "Échecs par contrôle", objets={"dataPoint": [obj(fill=coul(ROUGE))]}, tri=(m("Nb contrôles en échec"), "Descending"))
    p.tableau(380, 118, 1032, 666, [mois(), c("qualite_controles", "nom_grossiste", "Grossiste"), c("qualite_controles", "code_controle", "Code"), c("qualite_controles", "controle", "Contrôle"),
                                    c("qualite_controles", "statut", "Statut"), c("qualite_controles", "detail", "Détail")],
              "Journal des contrôles", largeurs={"dim_date.mois_annee": 90, "qualite_controles.nom_grossiste": 110, "qualite_controles.code_controle": 50, "qualite_controles.controle": 260, "qualite_controles.statut": 80, "qualite_controles.detail": 380},
              couleurs={"qualite_controles.statut": "Couleur statut"})
    p.boutons(1010, 128, 386, "qualite_controles", "statut", 4, "statut", "'Échec'", 26)
    P.append(p)

    # 7. Dictionnaire
    p = Page("dico", "Dictionnaire").entete(pays=False, annee=False)
    p.boutons(790, 72, 496, "dictionnaire_kpi", "domaine", 5, "domaine")
    k = "dictionnaire_kpi"
    p.tableau(G, 118, W, 666, [c(k, "domaine", "Domaine"), c(k, "indicateur", "Indicateur"), c(k, "definition", "Définition"), c(k, "regle_de_calcul", "Règle de calcul"),
                               c(k, "source", "Source"), c(k, "proprietaire_metier", "Propriétaire"), c(k, "niveau_fiabilite", "Fiabilité")],
              "Dictionnaire des indicateurs", "Une seule définition par indicateur, avec son propriétaire et son niveau de fiabilité.",
              largeurs={f"{k}.domaine": 80, f"{k}.indicateur": 170, f"{k}.definition": 380, f"{k}.regle_de_calcul": 280, f"{k}.source": 170, f"{k}.proprietaire_metier": 140, f"{k}.niveau_fiabilite": 120})
    P.append(p)

    # Fiche produit (extraction par clic droit)
    champ = cex("dim_produit", "libelle_produit")
    p = Page("fiche", "Fiche produit", visibility="HiddenInViewMode", type="Drillthrough",
             pageBinding={"name": "LiaisonFiche", "type": "Drillthrough", "parameters": [{"name": "ParamProduit", "boundFilter": "FiltreProduit", "fieldExpr": champ}]},
             filterConfig={"filters": [{"name": "FiltreProduit", "field": champ, "type": "Categorical", "howCreated": "Drillthrough"}]})
    p.add("actionButton", G, 18, 110, 30, objets={"icon": [obj(show=False)], "text": [obj(show=True), obj({"id": "default"}, text=txt("← Retour"))]},
          cont={"visualLink": [obj(show=True, type=txt("Back"))]})
    p.carte(G, 64, 900, 40, "Produit affiché", 18)
    p.kpi(X(0), 118, q4, "CA sell-out", "Texte CA", "CA Sell-out", "Delta CA", "=Couleur CA")
    p.kpi(X(1), 118, q4, "Réalisation de l'objectif", "Texte réalisation", "Réalisation objectif %", "Delta objectif", "=Couleur objectif", VERT)
    p.kpi(X(2), 118, q4, "Couverture de stock", "Texte couverture", "Couverture de stock (mois)", trait=BLEU)
    p.kpi(X(3), 118, q4, "Taux de rupture", "Texte rupture", "Taux de rupture %", trait=ROUGE)
    p.add("lineChart", G, 278, 860, 506, {"Category": [mois()], "Y": [m("CA Sell-out", "Réalisé"), m("Objectif CA", "Objectif"), m("CA Sell-out N-1", "N-1")]}, "CA, objectif et N-1 par mois",
          objets={"legend": [obj(show=True, position=txt("Bottom"))], "lineStyles": [obj(strokeWidth="2L"), obj({"metadata": "Mesures.CA Sell-out"}, strokeWidth="3L", areaShow=True), obj({"metadata": "Mesures.Objectif CA"}, lineStyle=txt("dashed"))],
                  "dataPoint": [obj({"metadata": "Mesures.CA Sell-out"}, fill=coul(AMBRE)), obj({"metadata": "Mesures.Objectif CA"}, fill=coul(BLEU)), obj({"metadata": "Mesures.CA Sell-out N-1"}, fill=coul(GRIS2))]})
    p.add("clusteredBarChart", 900, 278, 512, 506, {"Category": [c("dim_localite", "nom_zone", "Zone")], "Y": [m("CA Sell-out", "CA")]}, "CA par zone",
          objets={"dataPoint": [obj(fill=coul(AMBRE))]}, tri=(m("CA Sell-out"), "Descending"))
    P.append(p)

    # Infobulle
    p = Page("bulle", "Infobulle", 340, 190, visibility="HiddenInViewMode", type="Tooltip", pageBinding={"name": "LiaisonBulle", "type": "Tooltip"})
    p.kpi(0, 0, 340, "CA sell-out", "Texte CA", "CA Sell-out", "Delta CA", "=Couleur CA", h=140)
    p.carte(16, 152, 150, 26, "Texte couverture", 10, "=Couleur couverture")
    p.carte(170, 152, 154, 26, "Texte réalisation", 10, "=Couleur objectif", droite=True)
    P.append(p)
    return P


MESURES_DESIGN.append((A, "Produit affiché", "SELECTEDVALUE ( dim_produit[libelle_produit], \"Tous les produits\" )", None, "Nom du produit de la fiche."))
