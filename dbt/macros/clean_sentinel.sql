{#
    Freddie Mac encodes "not available" with sentinel values (9999 for credit
    score, 999 for LTV/DTI, ...). Turning them into NULL keeps averages and
    model features honest.
#}
{% macro clean_sentinel(column, sentinel, cast_as='integer') -%}
    cast(nullif(nullif(trim({{ column }}), ''), '{{ sentinel }}') as {{ cast_as }})
{%- endmacro %}
