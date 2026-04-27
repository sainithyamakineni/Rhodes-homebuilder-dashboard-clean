with source as (

    select *
    from {{ source('raw', 'REGIONAL_MANAGER_LOOKUP_RAW') }}

),

cleaned as (

    select
        trim(region) as region,
        trim(regional_manager) as regional_manager,
        sales_target_units,
        margin_target_pct

    from source

)

select * from cleaned