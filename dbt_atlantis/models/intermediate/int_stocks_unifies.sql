with stocks as (
    select * from {{ ref('stg_mednova__stocks') }}
    union all select * from {{ ref('stg_pharmaflux__stocks') }}
    union all select * from {{ ref('stg_sahelmed__stocks') }}
    union all select * from {{ ref('stg_camsante__stocks') }}
),
corr as (select * from {{ ref('stg_ref__correspondance_produits') }}),
produits as (select code_produit from {{ ref('stg_ref__produits') }})
select
    s.code_grossiste,
    s.mois,
    s.code_produit_source,
    coalesce(c.code_produit, p.code_produit) as code_produit,
    s.stock_fin,
    s._fichier
from stocks s
left join corr c on c.code_grossiste = s.code_grossiste and c.code_produit_grossiste = s.code_produit_source
left join produits p on p.code_produit = s.code_produit_source
