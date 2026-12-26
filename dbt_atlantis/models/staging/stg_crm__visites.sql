select
    matricule,
    date_visite::date as date_visite,
    code_localite,
    {{ en_nombre('nb_pharmacies_visitees') }}::int as nb_pharmacies_visitees
from {{ source('raw', 'crm_visites') }}
