-- Normalise un libellé saisi à la main pour pouvoir le comparer au référentiel :
-- majuscules, sans accents, '5ème' / '5e' / '1er' -> '5' / '1', abréviations Dla / Yde, espaces multiples.
{% macro normaliser_texte(col) -%}
trim(regexp_replace(regexp_replace(regexp_replace(regexp_replace(
    upper(translate({{ col }}, 'àâäáéèêëíîïìóôöòúùûüçñÀÂÄÁÉÈÊËÍÎÏÌÓÔÖÒÚÙÛÜÇÑ''-', 'aaaaeeeeiiiioooouuuucnAAAAEEEEIIIIOOOOUUUUCN  ')),
    '(\d+)\s*(EME|ER|E)\M', '\1', 'g'),
    '^DLA\M', 'DOUALA'),
    '^YDE\M', 'YAOUNDE'),
    '\s+', ' ', 'g'))
{%- endmacro %}
