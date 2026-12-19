{#
    Freddie Mac stores months as 'YYYYMM' text. Convert to the first day of
    the month as a DATE; blanks become NULL.
#}
{% macro yyyymm_to_date(column) -%}
    cast(strptime(nullif(trim({{ column }}), '') || '01', '%Y%m%d') as date)
{%- endmacro %}
