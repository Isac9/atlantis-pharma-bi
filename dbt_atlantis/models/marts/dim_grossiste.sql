select code_grossiste, nom_grossiste, code_pays, format_fichiers
from {{ ref('stg_ref__grossistes') }}
