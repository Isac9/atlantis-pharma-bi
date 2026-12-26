select matricule, nom_delegue, zones
from {{ source('raw', 'ref_delegues') }}
