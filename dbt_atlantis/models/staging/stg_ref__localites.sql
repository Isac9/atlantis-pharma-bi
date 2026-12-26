select
    code_localite,
    nom_localite,
    code_zone,
    nom_zone,
    code_pays,
    {{ normaliser_texte('nom_localite') }} as localite_normalisee
from {{ source('raw', 'ref_localites') }}
