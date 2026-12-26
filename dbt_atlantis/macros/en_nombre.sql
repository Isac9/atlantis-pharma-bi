-- Convertit un texte en nombre : accepte la virgule décimale et les espaces de milliers ; '' -> null.
{% macro en_nombre(col) -%}
nullif(replace(replace(trim({{ col }}), ' ', ''), ',', '.'), '')::numeric
{%- endmacro %}
