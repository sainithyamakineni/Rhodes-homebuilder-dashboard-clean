with sales as (

    select *
    from {{ ref('stg_homebuilder_sales') }}

),

managers as (

    select *
    from {{ ref('stg_regional_manager_lookup') }}

),

enriched as (

    select
        s.*,

        m.regional_manager,
        m.sales_target_units,
        m.margin_target_pct,

        case
            when lower(s.status) like '%cancel%' then 1
            else 0
        end as cancellation_flag,

        s.contract_price / nullif(s.sqft, 0) as price_per_sqft,

        datediff('day', s.contract_date, s.close_date) as days_to_close,

        s.contract_price * m.margin_target_pct as estimated_margin_amount

    from sales s
    left join managers m
        on lower(trim(s.region)) = lower(trim(m.region))

)

select * from enriched