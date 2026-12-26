select matricule, nom_delegue, zones from {{ ref('stg_ref__delegues') }}
