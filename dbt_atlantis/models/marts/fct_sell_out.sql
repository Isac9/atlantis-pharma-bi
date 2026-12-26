-- Ventes des grossistes aux pharmacies, valorisées au prix de cession labo pour être comparables au sell-in.
select
    v.mois,
    v.code_grossiste,
    g.code_pays,
    v.code_produit,
    v.code_localite,
    sum(v.quantite) as qte_sell_out,
    sum(v.quantite * p.prix_cession_ht) as ca_sell_out,
    sum(v.montant_declare) as montant_declare_grossiste
from {{ ref('int_ventes_unifiees') }} v
join {{ ref('stg_ref__grossistes') }} g on g.code_grossiste = v.code_grossiste
join {{ ref('stg_ref__produits') }} p on p.code_produit = v.code_produit
where v.code_localite is not null
group by 1, 2, 3, 4, 5
