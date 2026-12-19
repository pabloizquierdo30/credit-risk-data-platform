# Downloading the Freddie Mac data (manual, ~10 minutes)

Freddie Mac gives the Single-Family Loan-Level Dataset away for free, but you
need an account and must accept their terms of use. The terms do not allow
redistribution, so the data never goes into this repository.

1. Open the dataset page: https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset
2. Click **Access the data** and register (name, email, organisation can be
   "personal research"). Confirm the email and log in.
3. Accept the terms and conditions.
4. In the download page, under **Sample Datasets**, download a few years, for
   example `sample_2018.zip` ... `sample_2022.zip` (each one ~50k loans, a few
   hundred MB unzipped). Start with 2-3 years; you can add more later.
   - Optional: also download the **User Guide** and **File Layout** PDFs.
     `ingestion/freddie_mac/schema.py` follows that layout.
5. Save the zip files, unchanged, in `data/raw/freddie_mac/` inside the repo.
6. Extract them into the landing folder:

   ```bash
   python -m ingestion.freddie_mac prepare
   ```

7. Build the models:

   ```bash
   cd dbt
   dbt build --profiles-dir .
   ```

If you already ran the synthetic generator, delete `data/landing/freddie_mac/`
first so real and synthetic files are not mixed.
