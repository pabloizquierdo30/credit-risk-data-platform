-- Staging: one row per loan and reporting month.
-- Delinquency status in the file is text: '0', '1', '2', ... months past due,
-- and 'RA' for REO acquisition. We keep the raw code and add a numeric version.

with source as (

    select * from {{ source('freddie_mac', 'monthly_performance') }}

),

renamed as (

    select
        -- keys
        trim(column00)                                        as loan_id,
        {{ yyyymm_to_date('column01') }}                      as reporting_month,

        -- balance and status
        cast(nullif(trim(column02), '') as decimal(14, 2))    as current_upb,
        cast(nullif(trim(column31), '') as decimal(14, 2))    as interest_bearing_upb,
        cast(nullif(trim(column11), '') as decimal(14, 2))    as non_interest_bearing_upb,
        trim(column03)                                        as delinquency_status_code,
        try_cast(trim(column03) as integer)                   as months_past_due,
        cast(column04 as integer)                             as loan_age_months,
        cast(column05 as integer)                             as remaining_months_to_maturity,
        cast(nullif(trim(column10), '') as decimal(7, 3))     as current_interest_rate,
        {{ yyyymm_to_date('column12') }}                      as last_paid_installment_date,

        -- modifications and assistance
        coalesce(trim(column07) = 'Y', false)                 as is_modified,
        nullif(trim(column24), '')                            as payment_deferral_flag,
        nullif(trim(column29), '')                            as borrower_assistance_status_code,
        nullif(trim(column28), '')                            as delinquency_due_to_disaster_flag,

        -- termination (zero balance) and losses
        nullif(trim(column08), '')                            as zero_balance_code,
        {{ yyyymm_to_date('column09') }}                      as zero_balance_date,
        cast(nullif(trim(column26), '') as decimal(14, 2))    as zero_balance_removal_upb,
        try_cast(trim(column14) as decimal(14, 2))           as net_sale_proceeds,  -- can be 'C' (covered) or 'U' (unknown)
        cast(nullif(trim(column13), '') as decimal(14, 2))    as mi_recoveries,
        cast(nullif(trim(column15), '') as decimal(14, 2))    as non_mi_recoveries,
        cast(nullif(trim(column16), '') as decimal(14, 2))    as total_expenses,
        cast(nullif(trim(column21), '') as decimal(14, 2))    as actual_loss,
        {{ clean_sentinel('column25', '999') }}               as estimated_ltv_pct

    from source

)

select * from renamed
