{% test dbt_utils_positif_ou_nul(model, column_name) %}
select * from {{ model }} where {{ column_name }} < 0
{% endtest %}
