-- Test générique : la combinaison de colonnes doit être unique (sans dépendre du paquet dbt_utils).
{% test dbt_utils_unique_combinaison(model, colonnes) %}
select {{ colonnes | join(', ') }}, count(*) as nb
from {{ model }}
group by {{ colonnes | join(', ') }}
having count(*) > 1
{% endtest %}
