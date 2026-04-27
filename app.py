import streamlit as st
import pandas as pd
import plotly.express as px
import snowflake.connector

st.set_page_config(page_title="Rhodes Homebuilder Dashboard", layout="wide")

@st.cache_data
def load_data():
    conn = snowflake.connector.connect(
        user=st.secrets["snowflake"]["user"],
        password=st.secrets["snowflake"]["password"],
        account=st.secrets["snowflake"]["account"],
        warehouse=st.secrets["snowflake"]["warehouse"],
        database=st.secrets["snowflake"]["database"],
        schema=st.secrets["snowflake"]["schema"],
        role=st.secrets["snowflake"]["role"],
    )

    query = """
        SELECT *
        FROM RHODES_HOME_BUILDER_DB.STAGING.HOMEBUILDER_PERFORMANCE
    """

    df = pd.read_sql(query, conn)
    conn.close()
    return df


df = load_data()
df.columns = df.columns.str.lower()

st.title("Rhodes Homebuilder Sales Performance Dashboard")
st.caption("Interactive dashboard powered by Snowflake and dbt-transformed data")

df["contract_date"] = pd.to_datetime(df["contract_date"])

st.sidebar.header("Filters")

regions = st.sidebar.multiselect(
    "Region",
    sorted(df["region"].dropna().unique()),
    default=sorted(df["region"].dropna().unique())
)

communities = st.sidebar.multiselect(
    "Community",
    sorted(df["community"].dropna().unique()),
    default=sorted(df["community"].dropna().unique())
)

consultants = st.sidebar.multiselect(
    "Sales Consultant",
    sorted(df["sales_consultant"].dropna().unique()),
    default=sorted(df["sales_consultant"].dropna().unique())
)

date_range = st.sidebar.date_input(
    "Contract Date Range",
    value=(df["contract_date"].min(), df["contract_date"].max())
)

filtered = df[
    (df["region"].isin(regions)) &
    (df["community"].isin(communities)) &
    (df["sales_consultant"].isin(consultants))
]

if len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[
        (filtered["contract_date"].dt.date >= start_date) &
        (filtered["contract_date"].dt.date <= end_date)
    ]

total_revenue = filtered["contract_price"].sum()
total_contracts = filtered["contract_id"].nunique()
cancel_rate = filtered["cancellation_flag"].mean()
avg_ppsqft = filtered["price_per_sqft"].mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"${total_revenue:,.0f}")
c2.metric("Total Contracts", f"{total_contracts:,}")
c3.metric("Cancellation Rate", f"{cancel_rate:.1%}")
c4.metric("Avg Price / Sqft", f"${avg_ppsqft:,.0f}")

tab1, tab2, tab3, tab4 = st.tabs([
    "Executive Overview",
    "Region Performance",
    "Consultant Comparison",
    "AI Insights"
])

with tab1:
    st.subheader("Revenue Trend Over Time")
    trend = filtered.groupby("contract_date", as_index=False)["contract_price"].sum()
    fig = px.line(
        trend,
        x="contract_date",
        y="contract_price",
        title="Revenue Trend by Contract Date"
    )
    st.plotly_chart(
    fig,
    use_container_width=True,
    config={
        "displaylogo": False,
        "modeBarButtonsToRemove": [
            "zoom2d",          # remove Zoom (drag zoom)
            "pan2d",
            "lasso2d",
            "select2d",
            "autoScale2d",
            "resetScale2d"
        ]
    }
)

with tab2:
    st.subheader("Regional Performance")
    region_perf = filtered.groupby(["region", "regional_manager"], as_index=False).agg(
        revenue=("contract_price", "sum"),
        contracts=("contract_id", "nunique"),
        avg_price_per_sqft=("price_per_sqft", "mean"),
        cancellation_rate=("cancellation_flag", "mean"),
        avg_days_to_close=("days_to_close", "mean")
    )

    fig = px.scatter(
        region_perf,
        x="contracts",
        y="revenue",
        size="avg_price_per_sqft",
        color="region",
        hover_data=["regional_manager", "cancellation_rate", "avg_days_to_close"],
        title="Region Performance: Contracts vs Revenue"
    )
    st.plotly_chart(
    fig,
    use_container_width=True,
    config={
        "displaylogo": False,
        "modeBarButtonsToRemove": [
            "zoom2d",          # remove Zoom (drag zoom)
            "pan2d",
            "lasso2d",
            "select2d",
            "autoScale2d",
            "resetScale2d"
        ]
    }
)
    st.dataframe(region_perf, use_container_width=True)

with tab3:
    st.subheader("Sales Consultant Comparison")
    consultant_perf = filtered.groupby("sales_consultant", as_index=False).agg(
        revenue=("contract_price", "sum"),
        contracts=("contract_id", "nunique"),
        cancellation_rate=("cancellation_flag", "mean"),
        avg_days_to_close=("days_to_close", "mean")
    )

    fig = px.bar(
        consultant_perf.sort_values("revenue", ascending=False),
        x="sales_consultant",
        y="revenue",
        color="cancellation_rate",
        title="Consultant Revenue with Cancellation Risk"
    )
    st.plotly_chart(
    fig,
    use_container_width=True,
    config={
        "displaylogo": False,
        "modeBarButtonsToRemove": [
            "zoom2d",          # remove Zoom (drag zoom)
            "pan2d",
            "lasso2d",
            "select2d",
            "autoScale2d",
            "resetScale2d"
        ]
    }
)
    st.dataframe(consultant_perf, use_container_width=True)

with tab4:
    st.subheader("AI-Powered Insights (Snowflake Cortex)")

    # Prepare summary stats
    total_revenue = filtered["contract_price"].sum()
    cancel_rate = filtered["cancellation_flag"].mean()
    avg_days = filtered["days_to_close"].mean()

    # Create prompt
    prompt = f"""
    You are a business analyst.
    
    Analyze the following homebuilder sales data:
    
    Total Revenue: {total_revenue}
    Cancellation Rate: {cancel_rate:.2f}
    Average Days to Close: {avg_days:.1f}
    
    Provide 3 concise business insights and 1 recommendation.
    """

    # Connect to Snowflake
    conn = snowflake.connector.connect(
        user=st.secrets["snowflake"]["user"],
        password=st.secrets["snowflake"]["password"],
        account=st.secrets["snowflake"]["account"],
        warehouse=st.secrets["snowflake"]["warehouse"],
        database=st.secrets["snowflake"]["database"],
        schema=st.secrets["snowflake"]["schema"],
        role=st.secrets["snowflake"]["role"],
    )

    # Run Cortex AI
    query = f"""
    SELECT SNOWFLAKE.CORTEX.COMPLETE(
        'mistral-large',
        $$ {prompt} $$
    ) AS AI_RESPONSE
    """

    ai_result = pd.read_sql(query, conn)
    conn.close()

    # Display output
    st.caption("AI-generated insights based on real-time data using Snowflake Cortex")
    st.write(ai_result.iloc[0, 0])

    region_perf = filtered.groupby(["region", "regional_manager"], as_index=False).agg(
        revenue=("contract_price", "sum"),
        contracts=("contract_id", "nunique"),
        cancellation_rate=("cancellation_flag", "mean"),
        avg_days_to_close=("days_to_close", "mean")
    )

    top_region = region_perf.sort_values("revenue", ascending=False).iloc[0]
    highest_cancel = region_perf.sort_values("cancellation_rate", ascending=False).iloc[0]
    slow_close = region_perf.sort_values("avg_days_to_close", ascending=False).iloc[0]

    st.markdown(f"""
    **Summary Insights**

    - Highest revenue region: **{top_region['region']}**, managed by **{top_region['regional_manager']}**.
    - Highest cancellation rate: **{highest_cancel['region']}**.
    - Slowest average close time: **{slow_close['region']}**, averaging **{slow_close['avg_days_to_close']:.1f} days**.
    - Suggested action: review cancellation and closing-delay patterns in underperforming regions.
    """)