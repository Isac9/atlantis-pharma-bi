select
    'G01' as code_grossiste,
    to_date(_periode_fichier, 'YYYY-MM') as mois,
    code_art as code_produit_source,
    {{ en_nombre('stock_qte') }}::int as stock_fin,
    _fichier
from {{ source('raw', 'mednova_stocks') }}
