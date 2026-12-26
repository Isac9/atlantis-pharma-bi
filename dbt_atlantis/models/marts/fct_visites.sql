select
    v.date_visite,
    v.matricule,
    v.code_localite,
    l.code_pays,
    v.nb_pharmacies_visitees
from {{ ref('stg_crm__visites') }} v
join {{ ref('stg_ref__localites') }} l on l.code_localite = v.code_localite
