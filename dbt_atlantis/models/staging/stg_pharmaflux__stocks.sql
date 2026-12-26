select
    'G02' as code_grossiste,
    to_date(_periode_fichier, 'YYYY-MM') as mois,
    ean as code_produit_source,
    {{ en_nombre('stock_fin_de_mois') }}::int as stock_fin,
    _fichier
from {{ source('raw', 'pharmaflux_stocks') }}
