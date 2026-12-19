# orchestration (Dagster) – planned

Dagster will run the pipeline as software-defined assets:
`landing files -> dbt staging -> intermediate -> marts -> Azure SQL`,
using `dagster-dbt` so every dbt model shows up as an asset with its lineage,
plus a schedule and asset checks backed by the dbt tests.
