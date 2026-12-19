# intermediate

Business logic built on top of staging, still at a fine grain. Planned (next PRs):

- `int_loan_months` – loan x month panel with origination attributes joined,
  previous-month status and a standard delinquency bucket (Current, 30, 60, 90+, Default).
- `int_loan_outcomes` – one row per loan: first 90+ DPD date, termination reason,
  loss amount and loss severity.
