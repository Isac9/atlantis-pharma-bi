select
    'G04' as code_grossiste,
    to_date(_periode_fichier, 'YYYY-MM') as mois,
    product_code as code_produit_source,
    {{ en_nombre('closing_stock') }}::int as stock_fin,
    _fichier
from {{ source('raw', 'camsante_stocks') }}
