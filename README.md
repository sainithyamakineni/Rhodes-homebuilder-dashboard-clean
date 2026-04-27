# 🏡 Homebuilder Sales Analytics & AI Dashboard

## 📌 Overview
This project builds an end-to-end data pipeline and AI-powered dashboard to analyze homebuilder sales performance. It combines **Snowflake**, **dbt**, and **Streamlit** to deliver business insights and an interactive decision-support tool.

---

## 🏗️ Architecture

---

## 🧱 Data Pipeline

### Snowflake
- Created database: `RHODES_HOME_BUILDER_DB`
- Organized schemas:
  - `RAW` → Source tables
  - `STAGING` → Cleaned data
  - `MARTS` → Analysis-ready data

### dbt Models

**Staging Layer**
- `stg_homebuilder_sales`
- `stg_regional_manager_lookup`
- Cleans and standardizes raw data

**Intermediate Layer**
- `int_homebuilder_sales_enriched`
- Joins sales with regional manager lookup
- Adds business metrics:
  - price_per_sqft
  - days_to_close
  - cancellation_flag
  - estimated_margin_amount

**Mart Layer**
- `homebuilder_performance`
- Final dataset used for analytics and dashboard

---

## 📊 Dashboard Features (Streamlit)

### Visualizations
- Revenue trend over time
- Region performance (scatter analysis)
- Consultant comparison
- KPI summary (Revenue, Contracts, Cancellation Rate, Price/Sqft)

### Interactivity
- Region filter
- Community filter
- Consultant filter
- Date range selection

---

## 🤖 AI Features (Snowflake Cortex)

### 1. AI Insights
- Uses `SNOWFLAKE.CORTEX.COMPLETE`
- Generates business insights from live data
- Provides recommendations for leadership

### 2. Natural Language Query
- Users can ask questions like:
  - “Which region has highest revenue?”
  - “Which consultant is performing best?”
- AI answers using **only dashboard data**
- Context-aware and filter-sensitive

---

## 🎯 Business Value

- Identifies top-performing regions and consultants
- Highlights cancellation risks and operational delays
- Provides actionable recommendations
- Enables non-technical users to query data using plain English

---

## 🛠️ Tech Stack

- **Snowflake** – Data warehouse
- **dbt Cloud** – Data transformation
- **Streamlit** – Dashboard
- **Snowflake Cortex** – AI/ML functions
- **Python (Pandas, Plotly)** – Data processing & visualization

---

## 🔗 Live Dashboard

👉 https://rhodes-homebuilder-dashboard-vpwgfmzxwlzkfn6cyyco7s.streamlit.app/<img width="1092" height="38" alt="image" src="https://github.com/user-attachments/assets/b49b7ad2-6e1b-43ac-b6f0-0c686cd697b9" />


## 👩‍💻 Author

Sai Nithya Makineni
