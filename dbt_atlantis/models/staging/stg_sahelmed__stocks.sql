select
    'G03' as code_grossiste,
    to_date(_periode_fichier, 'YYYY-MM') as mois,
    code_produit as code_produit_source,
    {{ en_nombre('stock_fin') }}::int as stock_fin,
    _fichier
from {{ source('raw', 'sahelmed_stocks') }}
