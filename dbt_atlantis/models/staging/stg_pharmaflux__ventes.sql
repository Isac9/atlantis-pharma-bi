-- Pharmaflux CI : classeur Excel mensuel, codes EAN.
select
    'G02' as code_grossiste,
    date_trunc('month', mois::timestamp)::date as mois,
    ean as code_produit_source,
    localite as localite_source,
    {{ en_nombre('quantite') }}::int as quantite,
    {{ en_nombre('montant_ht') }} as montant_declare,
    _fichier, _ligne::int as _ligne, 1 as version_fichier
from {{ source('raw', 'pharmaflux_ventes') }}
