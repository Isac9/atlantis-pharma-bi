-- Contrôle de cohérence par grossiste, produit et mois :
--   stock fin attendu = stock fin du mois précédent + sell-in net du mois (ERP) - sell-out déclaré du mois
-- Un stock déclaré nettement plus bas que l'attendu veut dire que le grossiste a vendu plus qu'il ne l'a déclaré.
with stocks as (
    select code_grossiste, code_produit, mois, sum(stock_fin) as stock_fin
    from {{ ref('int_stocks_unifies') }} where code_produit is not null
    group by 1, 2, 3
),
sell_out as (
    select code_grossiste, code_produit, mois, sum(quantite) as qte_sell_out
    from {{ ref('int_ventes_unifiees') }} where code_produit is not null
    group by 1, 2, 3
),
sell_in as (
    select g.code_grossiste, f.code_produit, f.mois, sum(f.quantite) as qte_sell_in
    from {{ ref('stg_erp__factures') }} f
    join {{ ref('stg_ref__grossistes') }} g on g.code_client_erp = f.code_client
    group by 1, 2, 3
)
select
    s.code_grossiste,
    s.code_produit,
    s.mois,
    prec.stock_fin as stock_debut,
    coalesce(i.qte_sell_in, 0) as qte_sell_in,
    coalesce(o.qte_sell_out, 0) as qte_sell_out,
    s.stock_fin,
    prec.stock_fin + coalesce(i.qte_sell_in, 0) - coalesce(o.qte_sell_out, 0) as stock_fin_attendu,
    s.stock_fin - (prec.stock_fin + coalesce(i.qte_sell_in, 0) - coalesce(o.qte_sell_out, 0)) as ecart_qte
from stocks s
left join stocks prec
    on prec.code_grossiste = s.code_grossiste and prec.code_produit = s.code_produit
   and prec.mois = (s.mois - interval '1 month')::date
left join sell_in i on i.code_grossiste = s.code_grossiste and i.code_produit = s.code_produit and i.mois = s.mois
left join sell_out o on o.code_grossiste = s.code_grossiste and o.code_produit = s.code_produit and o.mois = s.mois
