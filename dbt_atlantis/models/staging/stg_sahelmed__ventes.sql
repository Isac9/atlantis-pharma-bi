-- SahelMed BF : CSV UTF-8 ; un mois peut être renvoyé corrigé (fichier _v2) : on garde la dernière version.
with source as (
    select *,
        coalesce(substring(_fichier from '_v(\d+)\.csv$')::int, 1) as version_fichier
    from {{ source('raw', 'sahelmed_ventes') }}
),
derniere as (
    select date_periode, max(version_fichier) as version_max from source group by date_periode
)
select
    'G03' as code_grossiste,
    s.date_periode::date as mois,
    s.code_produit as code_produit_source,
    s.code_localite as localite_source,
    {{ en_nombre('s.quantite') }}::int as quantite,
    {{ en_nombre('s.montant_ht') }} as montant_declare,
    s._fichier, s._ligne::int as _ligne, s.version_fichier
from source s
join derniere d on d.date_periode = s.date_periode and d.version_max = s.version_fichier
