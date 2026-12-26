select code_grossiste, nom_grossiste, code_pays, code_client_erp, format_fichiers
from {{ source('raw', 'ref_grossistes') }}
