-- Résultat de tous les contrôles qualité, une ligne par contrôle, grossiste et mois.
{% set seuil_ecart = 0.10 %}  {# calibré : hors anomalie, les écarts sur 2 mois restent sous 7,1 % #}
with mois_attendus as (
    select g.code_grossiste, g.code_pays, m::date as mois
    from {{ ref('stg_ref__grossistes') }} g
    cross join generate_series('2024-01-01'::date,
        (select max(mois) from {{ ref('int_ventes_unifiees') }}), interval '1 month') m
),
ventes_recues as (
    select code_grossiste, mois, count(*) as nb_lignes,
           count(*) filter (where code_produit is null) as nb_produits_inconnus,
           count(*) filter (where code_localite is null) as nb_localites_inconnues,
           string_agg(distinct case when code_produit is null then code_produit_source end, ', ') as codes_inconnus,
           string_agg(distinct case when code_localite is null then localite_source end, ', ') as localites_inconnues
    from {{ ref('int_ventes_unifiees') }} group by 1, 2
),
stocks_recus as (
    select distinct code_grossiste, mois from {{ ref('int_stocks_unifies') }}
),
rappro_mois as (
    select code_grossiste, mois,
           sum(ecart_qte) as ecart_qte,
           sum(qte_sell_out) as qte_sell_out,
           count(*) filter (where stock_debut is null) as nb_sans_stock_debut,
           count(*) as nb
    from {{ ref('int_rapprochement_stocks') }} group by 1, 2
),
-- Sur 2 mois glissants : une facture datée du 30 du mois M-1 mais reçue en M crée un écart négatif en M-1
-- et positif en M. En cumulant les 2 mois, ces décalages de date s'annulent ; une vraie sous-déclaration reste.
rappro as (
    select r.code_grossiste, r.mois,
           r.ecart_qte + coalesce(p.ecart_qte, 0) as ecart_qte,
           r.qte_sell_out + coalesce(p.qte_sell_out, 0) as qte_sell_out,
           r.nb_sans_stock_debut, r.nb
    from rappro_mois r
    left join rappro_mois p on p.code_grossiste = r.code_grossiste and p.mois = (r.mois - interval '1 month')::date
),
versions as (
    select date_periode::date as mois, count(distinct _fichier) as nb_fichiers, string_agg(distinct _fichier, ', ') as fichiers
    from {{ source('raw', 'sahelmed_ventes') }} group by 1 having count(distinct _fichier) > 1
),
controles as (
    select 'C1' as code_controle, 'Fichier de ventes reçu' as controle, a.code_grossiste, a.code_pays, a.mois,
           coalesce(v.nb_lignes, 0)::numeric as valeur, null::numeric as seuil,
           case when v.nb_lignes is null then 'Échec' else 'OK' end as statut,
           case when v.nb_lignes is null then 'Aucun fichier de ventes reçu pour ce mois' end as detail
    from mois_attendus a left join ventes_recues v using (code_grossiste, mois)
    union all
    select 'C2', 'Fichier de stocks reçu', a.code_grossiste, a.code_pays, a.mois,
           null, null,
           case when s.mois is null then 'Échec' else 'OK' end,
           case when s.mois is null then 'Aucun fichier de stocks reçu pour ce mois' end
    from mois_attendus a left join stocks_recus s using (code_grossiste, mois)
    union all
    select 'C3', 'Codes produits reconnus', a.code_grossiste, a.code_pays, a.mois,
           v.nb_produits_inconnus, 0,
           case when v.nb_produits_inconnus > 0 then 'Échec' else 'OK' end,
           case when v.nb_produits_inconnus > 0 then v.nb_produits_inconnus || ' lignes avec code inconnu : ' || v.codes_inconnus end
    from mois_attendus a join ventes_recues v using (code_grossiste, mois)
    union all
    select 'C4', 'Localités reconnues', a.code_grossiste, a.code_pays, a.mois,
           v.nb_localites_inconnues, 0,
           case when v.nb_localites_inconnues > 0 then 'Échec' else 'OK' end,
           case when v.nb_localites_inconnues > 0 then v.nb_localites_inconnues || ' lignes avec localité inconnue : ' || left(v.localites_inconnues, 300) end
    from mois_attendus a join ventes_recues v using (code_grossiste, mois)
    union all
    select 'C5', 'Rapprochement stock / sell-in / sell-out (2 mois glissants)', a.code_grossiste, a.code_pays, a.mois,
           round(r.ecart_qte / nullif(r.qte_sell_out, 0), 4), {{ seuil_ecart }},
           case when r.nb_sans_stock_debut = r.nb then 'Non calculable'
                when abs(r.ecart_qte / nullif(r.qte_sell_out, 0)) > {{ seuil_ecart }} then 'Échec'
                else 'OK' end,
           case when r.nb_sans_stock_debut = r.nb then 'Pas de stock du mois précédent'
                when abs(r.ecart_qte / nullif(r.qte_sell_out, 0)) > {{ seuil_ecart }} then
                    'Écart de ' || r.ecart_qte || ' boîtes sur 2 mois (' || round(100 * r.ecart_qte / nullif(r.qte_sell_out, 0), 1) || ' % du sell-out déclaré)'
                    || case when r.ecart_qte < 0 then ' : ventes probablement sous-déclarées' else ' : stock supérieur à l''attendu' end
           end
    from mois_attendus a join rappro r using (code_grossiste, mois)
    union all
    select 'C6', 'Fichier renvoyé en plusieurs versions', 'G03', 'BF', v.mois,
           v.nb_fichiers, 1, 'Info', 'Dernière version conservée parmi : ' || v.fichiers
    from versions v
)
select
    c.*,
    g.nom_grossiste,
    case c.statut when 'Échec' then 1 else 0 end as est_echec
from controles c
join {{ ref('stg_ref__grossistes') }} g using (code_grossiste)
