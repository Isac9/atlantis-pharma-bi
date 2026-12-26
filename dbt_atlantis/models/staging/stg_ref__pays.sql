select code_pays, nom_pays, devise
from {{ source('raw', 'ref_pays') }}
