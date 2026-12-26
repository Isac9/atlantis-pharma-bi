select mois, code_pays, code_produit, objectif_ca
from {{ ref('stg_finance__objectifs') }}
