-- Les 4 grossistes dans un seul format, avec les codes produits et localités du référentiel labo.
-- Les lignes non reconnues sont gardées (code à null) : elles sont comptées par les contrôles qualité.
with ventes as (
    select * from {{ ref('stg_mednova__ventes') }}
    union all select * from {{ ref('stg_pharmaflux__ventes') }}
    union all select * from {{ ref('stg_sahelmed__ventes') }}
    union all select * from {{ ref('stg_camsante__ventes') }}
),
corr as (select * from {{ ref('stg_ref__correspondance_produits') }}),
produits as (select code_produit from {{ ref('stg_ref__produits') }}),
localites as (select code_localite, localite_normalisee from {{ ref('stg_ref__localites') }}),
alias as (select localite_normalisee, code_localite from {{ ref('alias_localites') }})

select
    v.code_grossiste,
    v.mois,
    v.code_produit_source,
    coalesce(c.code_produit, p.code_produit) as code_produit,
    v.localite_source,
    coalesce(l_code.code_localite, l_nom.code_localite, a.code_localite) as code_localite,
    v.quantite,
    v.montant_declare,
    v._fichier,
    v._ligne,
    v.version_fichier
from ventes v
left join corr c on c.code_grossiste = v.code_grossiste and c.code_produit_grossiste = v.code_produit_source
left join produits p on p.code_produit = v.code_produit_source
left join localites l_code on l_code.code_localite = v.localite_source
left join localites l_nom on l_nom.localite_normalisee = {{ normaliser_texte('v.localite_source') }}
left join alias a on a.localite_normalisee = {{ normaliser_texte('v.localite_source') }}
