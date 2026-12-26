select
    code_produit,
    libelle_produit,
    classe_therapeutique,
    {{ en_nombre('prix_cession_ht') }} as prix_cession_ht,
    date_lancement::date as date_lancement
from {{ source('raw', 'ref_produits') }}
