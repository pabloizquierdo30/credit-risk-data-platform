# credit-risk-data-platform

End-to-end credit risk data platform built on public US mortgage data
(Freddie Mac Single-Family Loan-Level Dataset): ingestion, layered dbt models,
data quality tests and the Key Risk Indicators (KRIs) a credit risk team
monitors every month: delinquency, roll rates, vintage curves and cure rates.

It runs fully on a laptop (DuckDB) and, in later stages, on Databricks Free
Edition, with the final aggregated tables served from Azure SQL Database.

> Status: **work in progress**. See the [roadmap](#roadmap).

## Why this project

Credit risk reporting usually lives in spreadsheets and long stored
procedures. This repository shows how the same KRIs can be produced with
modern data engineering practice: version-controlled SQL, automated tests,
documented lineage, reproducible environments and CI.

## Architecture

```
 Freddie Mac (manual download)           synthetic generator (CI / no account)
            │                                          │
            ▼                                          ▼
   data/raw/*.zip ──prepare──▶ data/landing/*.txt  (pipe-delimited, no header)
                                       │
                                       ▼  read directly by DuckDB
 ┌──────────────────────────── dbt ────────────────────────────┐
 │ staging        rename, type, clean sentinels  (views)       │
 │ intermediate   loan-month panel, buckets, outcomes (tables) │
 │ marts          KRIs: delinquency, roll rates, vintages,     │
 │                cure rates                     (tables)      │
 │ + data tests on every layer                                 │
 └─────────────────────────────────────────────────────────────┘
            │                                   │
            ▼                                   ▼
   DuckDB (local warehouse)            Azure SQL Database (marts only)
                                                │
                                                ▼
                                        Power BI / dashboards

 Orchestration: Dagster (dagster-dbt assets, schedules, asset checks)
 Cloud variant: Databricks Free Edition (PySpark + Delta + dbt-databricks)
```

| Layer | Tool | Purpose |
|---|---|---|
| Ingestion | Python (`ingestion/`) | Unzip downloads into a landing zone; generate synthetic data |
| Storage / compute | DuckDB, later Databricks | Query files in place, local warehouse |
| Transformation | dbt (`dbt/`) | Staging → intermediate → marts, tests, docs |
| Orchestration | Dagster (`orchestration/`) | Scheduling, lineage, asset checks |
| Serving | Azure SQL (`serving/`) | Aggregated KRI tables for BI |
| CI | GitHub Actions | Lint + `dbt build` on synthetic data for every PR |

## Repository layout

```
├── ingestion/freddie_mac/   # file layouts, unzip step, synthetic data generator
├── dbt/                     # dbt project (DuckDB profile included)
│   ├── models/staging/      # 1:1 with source files
│   ├── models/intermediate/ # business logic (next PRs)
│   ├── models/marts/        # KRI tables (next PRs)
│   ├── macros/              # reusable SQL snippets
│   └── tests/               # singular data tests
├── orchestration/           # Dagster (planned)
├── databricks/              # Databricks version (planned)
├── serving/azure_sql/       # publishing marts to Azure SQL (planned)
├── docs/                    # how-tos (e.g. data download)
└── data/                    # local data, git-ignored
```

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# Option A: synthetic data (no account needed, ~2k loans)
python -m ingestion.freddie_mac synthetic

# Option B: real data, see docs/freddie_mac_download.md
python -m ingestion.freddie_mac prepare

cd dbt
dbt build --profiles-dir .       # builds the models and runs every data test
dbt docs generate --profiles-dir . && dbt docs serve --profiles-dir .   # lineage graph
```

The warehouse is written to `data/warehouse.duckdb`; open it with the DuckDB
CLI or any SQL client (e.g. DBeaver) to explore the `staging` schema.

## Data

[Freddie Mac Single-Family Loan-Level Dataset](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset):
fixed-rate mortgages acquired by Freddie Mac since 1999, with an origination
file (one row per loan) and a monthly performance file (one row per loan and
month: balance, delinquency status, modifications, termination and losses).
The yearly *sample* files (50k loans per vintage) are used.

The data requires a free registration and may not be redistributed, so it is
never committed. The synthetic generator reproduces the file layout so the
pipeline and CI run without it. No proprietary or employer data is used.

## KRIs (planned marts)

- **Delinquency rates**: share of balance 30+, 60+, 90+ days past due by month and segment.
- **Roll rates**: month-over-month transition matrix between delinquency buckets.
- **Vintage curves**: cumulative 90+ DPD / default rate by origination cohort and months on book.
- **Cure rates**: share of delinquent loans that return to current.
- **Loss severity**: realised loss over defaulted balance.

## Roadmap

- [x] **PR 1 – Foundations**: repo structure, ingestion, synthetic data, dbt staging + tests, CI
- [ ] PR 2 – Intermediate layer: loan-month panel, delinquency buckets, loan outcomes
- [ ] PR 3 – Marts: delinquency, roll rates, vintages, cure rates (+ tests)
- [ ] PR 4 – Data quality: freshness, reconciliations, unit tests on business logic
- [ ] PR 5 – Orchestration with Dagster
- [ ] PR 6 – Databricks Free Edition version (PySpark + Delta)
- [ ] PR 7 – Publish marts to Azure SQL Database (free tier)
- [ ] PR 8 – Dashboard and write-up of findings

## License

Code under the MIT License. The Freddie Mac data is subject to Freddie Mac's
own terms of use.
