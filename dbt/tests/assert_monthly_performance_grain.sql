-- Singular test: returns the rows that break the rule; dbt fails if any come back.
-- Rule: a loan has at most one record per reporting month.
select
    loan_id,
    reporting_month,
    count(*) as n_records
from {{ ref('stg_freddie_mac__monthly_performance') }}
group by 1, 2
having count(*) > 1
