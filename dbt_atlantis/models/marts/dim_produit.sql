select
    code_produit,
    libelle_produit,
    classe_therapeutique,
    prix_cession_ht,
    date_lancement,
    case when date_lancement >= '2026-01-01' then 'Lancement 2026' else 'Gamme historique' end as statut_produit
from {{ ref('stg_ref__produits') }}
