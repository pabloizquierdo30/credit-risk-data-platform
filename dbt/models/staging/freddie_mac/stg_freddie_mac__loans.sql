-- Staging: one row per loan. Only renaming, typing and cleaning of sentinel
-- values happen here; no business logic (that belongs to intermediate).
-- Column positions follow the official file layout (see ingestion/freddie_mac/schema.py).

with source as (

    select * from {{ source('freddie_mac', 'origination') }}

),

renamed as (

    select
        -- keys
        trim(column19)                                        as loan_id,
        regexp_extract(filename, 'sample_orig_(\d{4})', 1)    as source_file_year,

        -- dates
        {{ yyyymm_to_date('column01') }}                      as first_payment_date,
        {{ yyyymm_to_date('column03') }}                      as maturity_date,

        -- borrower
        {{ clean_sentinel('column00', '9999') }}              as credit_score,
        {{ clean_sentinel('column09', '999') }}               as original_dti_pct,
        {{ clean_sentinel('column22', '99') }}                as number_of_borrowers,
        nullif(trim(column02), '9')                           as first_time_homebuyer_flag,

        -- loan
        cast(column10 as decimal(14, 2))                      as original_upb,
        cast(column12 as decimal(7, 3))                       as original_interest_rate,
        cast(column21 as integer)                             as original_loan_term_months,
        {{ clean_sentinel('column11', '999') }}               as original_ltv_pct,
        {{ clean_sentinel('column08', '999') }}               as original_cltv_pct,
        {{ clean_sentinel('column05', '999') }}               as mortgage_insurance_pct,
        nullif(trim(column20), '9')                           as loan_purpose,
        nullif(trim(column13), '9')                           as channel,
        trim(column15)                                        as amortization_type,
        trim(column14)                                        as prepayment_penalty_flag,
        trim(column30)                                        as interest_only_indicator,

        -- property
        nullif(trim(column07), '9')                           as occupancy_status,
        nullif(trim(column17), '99')                          as property_type,
        {{ clean_sentinel('column06', '99') }}                as number_of_units,
        trim(column16)                                        as property_state,
        nullif(trim(column18), '')                            as postal_code,
        nullif(trim(column04), '')                            as msa,

        -- parties
        trim(column23)                                        as seller_name,
        trim(column24)                                        as servicer_name

    from source

)

select * from renamed
