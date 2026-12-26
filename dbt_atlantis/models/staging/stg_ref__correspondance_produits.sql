-- Table de correspondance envoyée par le labo + compléments ajoutés par l'équipe data (seed),
-- par exemple quand un grossiste crée un code pour un nouveau produit.
select code_grossiste, code_produit_grossiste, code_produit, 'referentiel labo' as origine
from {{ source('raw', 'ref_correspondance_produits') }}
union all
select code_grossiste, code_produit_grossiste, code_produit, 'complement equipe data' as origine
from {{ ref('complements_correspondance_produits') }}
