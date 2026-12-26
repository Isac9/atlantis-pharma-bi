-- Calendrier jour par jour (Power BI en a besoin pour les calculs YTD, N-1, 3 derniers mois).
select
    d::date as date,
    extract(year from d)::int as annee,
    extract(month from d)::int as num_mois,
    (array['Janvier','Février','Mars','Avril','Mai','Juin','Juillet','Août','Septembre','Octobre','Novembre','Décembre'])[extract(month from d)::int] as nom_mois,
    (array['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.','oct.','nov.','déc.'])[extract(month from d)::int]
        || ' ' || extract(year from d)::int as mois_annee,
    to_char(d, 'YYYY-MM') as annee_mois,
    'T' || extract(quarter from d)::int as trimestre,
    date_trunc('month', d)::date as debut_mois
from generate_series('2023-01-01'::date, '2026-12-31'::date, interval '1 day') d
