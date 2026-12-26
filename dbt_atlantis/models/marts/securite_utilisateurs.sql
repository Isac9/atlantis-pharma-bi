-- Qui voit quel pays dans Power BI (sécurité au niveau des lignes dynamique).
select lower(email) as email, code_pays from {{ ref('seed_securite_utilisateurs') }}
