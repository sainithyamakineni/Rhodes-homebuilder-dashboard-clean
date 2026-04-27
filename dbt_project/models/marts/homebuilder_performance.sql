with final as (

    select *
    from {{ ref('int_homebuilder_sales_enriched') }}

)

select * from final
