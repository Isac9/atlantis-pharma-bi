-- Objectifs finance : 'Jan-26' -> 2026-01-01 (le fichier Excel est remis en format long à l'ingestion).
select
    pays as code_pays,
    code_produit,
    to_date(mois_libelle, 'Mon-YY') as mois,
    {{ en_nombre('objectif') }} as objectif_ca,
    _fichier
from {{ source('raw', 'finance_objectifs') }}
where {{ en_nombre('objectif') }} is not null
