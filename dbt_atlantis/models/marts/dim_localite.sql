select code_localite, nom_localite, code_zone, nom_zone, code_pays
from {{ ref('stg_ref__localites') }}
