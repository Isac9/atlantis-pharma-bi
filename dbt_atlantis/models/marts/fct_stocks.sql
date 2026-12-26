-- Stock de fin de mois chez chaque grossiste (donnée semi-additive : ne jamais additionner des mois entre eux).
select
    s.mois,
    s.code_grossiste,
    g.code_pays,
    s.code_produit,
    sum(s.stock_fin) as stock_fin_qte,
    sum(s.stock_fin * p.prix_cession_ht) as stock_fin_valeur,
    case when sum(s.stock_fin) <= 0 then 1 else 0 end as en_rupture
from {{ ref('int_stocks_unifies') }} s
join {{ ref('stg_ref__grossistes') }} g on g.code_grossiste = s.code_grossiste
join {{ ref('stg_ref__produits') }} p on p.code_produit = s.code_produit
group by 1, 2, 3, 4
