select code_pays, nom_pays, devise from {{ ref('stg_ref__pays') }}
