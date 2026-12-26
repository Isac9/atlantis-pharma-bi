-- Export ERP des factures (FA) et avoirs (AV) du labo vers les grossistes = sell-in.
select
    num_piece,
    type_piece,
    date_piece::date as date_piece,
    date_trunc('month', date_piece::date)::date as mois,
    code_client,
    code_article as code_produit,
    {{ en_nombre('quantite') }}::int as quantite,
    {{ en_nombre('prix_unitaire_ht') }} as prix_unitaire_ht,
    {{ en_nombre('taux_remise') }} as taux_remise,
    devise,
    _fichier
from {{ source('raw', 'erp_factures') }}
