-- CamSanté CM : CSV latin-1, colonnes en anglais, localités saisies à la main (noms, pas codes).
select
    'G04' as code_grossiste,
    to_date(period, 'YYYYMM') as mois,
    product_code as code_produit_source,
    locality as localite_source,
    {{ en_nombre('qty_sold') }}::int as quantite,
    {{ en_nombre('amount_xaf') }} as montant_declare,
    _fichier, _ligne::int as _ligne, 1 as version_fichier
from {{ source('raw', 'camsante_ventes') }}
