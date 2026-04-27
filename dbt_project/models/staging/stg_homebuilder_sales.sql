with source as (

    select *
    from {{ source('raw', 'HOME_BUILDER_SALES_RAW') }}

),

cleaned as (

    select
        trim(contract_id) as contract_id,
        trim(community) as community,
        trim(city) as city,
        trim(region) as region,
        trim(plan_name) as plan_name,

        sqft,
        bedrooms,
        bathrooms,
        base_price,
        upgrade_amount,
        incentive_amount,
        contract_price,

        try_to_date(contract_date) as contract_date,
        try_to_date(close_date) as close_date,

        trim(status) as status,
        trim(buyer_source) as buyer_source,
        trim(loan_type) as loan_type,
        trim(sales_consultant) as sales_consultant

    from source

)

select * from cleaned