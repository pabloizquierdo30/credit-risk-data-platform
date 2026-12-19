# marts

Aggregated tables ready for dashboards and for publishing to Azure SQL.
Planned KRIs (next PRs):

- `fct_delinquency_monthly` – 30+/60+/90+ DPD rates by month and segment.
- `fct_roll_rates` – month-over-month transition matrix between delinquency buckets.
- `fct_vintage_curves` – cumulative 90+ DPD / default rate by origination vintage and loan age.
- `fct_cure_rates` – share of delinquent loans returning to current.
