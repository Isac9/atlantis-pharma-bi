-- Factures (FA) et avoirs (AV) du labo aux grossistes.
select
    f.num_piece,
    f.type_piece,
    f.date_piece,
    f.mois,
    g.code_grossiste,
    g.code_pays,
    f.code_produit,
    f.quantite as qte_sell_in,
    f.quantite * f.prix_unitaire_ht as montant_brut,
    round(f.quantite * f.prix_unitaire_ht * (1 - f.taux_remise), 0) as montant_net,
    f.devise
from {{ ref('stg_erp__factures') }} f
join {{ ref('stg_ref__grossistes') }} g on g.code_client_erp = f.code_client
