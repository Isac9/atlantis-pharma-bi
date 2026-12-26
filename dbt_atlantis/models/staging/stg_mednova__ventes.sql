-- MedNova CI : CSV ';', décimale virgule, période MM/AAAA, codes produits propres à MedNova.
select
    'G01' as code_grossiste,
    to_date(periode, 'MM/YYYY') as mois,
    code_art as code_produit_source,
    code_loc as localite_source,
    {{ en_nombre('qte_vendue') }}::int as quantite,
    {{ en_nombre('ca_ht') }} as montant_declare,
    _fichier, _ligne::int as _ligne, 1 as version_fichier
from {{ source('raw', 'mednova_ventes') }}
