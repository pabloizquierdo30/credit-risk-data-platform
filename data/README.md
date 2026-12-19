# data/

Local data lake. Everything in here is git-ignored except this file.

```
data/
├── raw/freddie_mac/        # zip files exactly as downloaded (sample_YYYY.zip)
├── landing/freddie_mac/    # extracted pipe-delimited files read by dbt
│   ├── sample_orig_YYYY.txt
│   └── sample_svcg_YYYY.txt
└── warehouse.duckdb        # DuckDB database produced by dbt
```

Freddie Mac's terms of use do not allow redistributing the dataset, which is
another reason why the data stays out of the repository.
