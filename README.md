# A/B Testing & Statistical Hypothesis Testing

## Project Overview

This project analyzes website A/B testing data to understand whether a new website design improves customer conversion rate and revenue compared to the existing website design.

The project focuses on conversion rate, total revenue, revenue per visitor, customer behaviour, and website performance.

Python, SQL, Excel, and Power BI are used for data cleaning, analysis, statistical testing, and dashboard creation.

## Dataset

> The dataset is synthetic (sample data generated for this project). It is not real company data.

- [Dataset](https://github.com/monuyadav202403146-lang/AB-Testing-Statistical-Hypothesis-Testing/blob/main/AB_Test_Dataset.xlsx)


## Project Structure

- **Python:** Data cleaning, exploratory data analysis, and statistical testing.
- **SQL Scripts:** Data querying and performance comparison.
- **Excel:** Data analysis and summaries.
- **Power BI Dashboard:** Interactive visual representation of the analysis.

```text
A_B_Testing_Project/
│
├── data/
│
├── python/
│
├── sql/
│
├── powerbi/
│
├── main.pbix
├── README.md
├── requirements.txt
├── run_all.py
└── .gitignore
```
## SQL Queries Used

```sql
-- Q1: Data quality (row counts, duplicates, nulls)
SELECT COUNT(*) AS total_rows,
       COUNT(DISTINCT user_id) AS distinct_users,
       SUM(CASE WHEN age_group IS NULL THEN 1 ELSE 0 END) AS missing_age_group,
       MIN(visit_date) AS first_day, MAX(visit_date) AS last_day
FROM ab_test;

-- Q2: Sample ratio check
SELECT grp, COUNT(*) AS users,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_traffic
FROM ab_test
GROUP BY grp;

-- Q3: Core KPIs by group
SELECT grp,
       COUNT(*) AS visitors,
       SUM(converted) AS orders,
       ROUND(100.0 * SUM(converted) / COUNT(*), 2) AS conversion_rate_pct,
       ROUND(SUM(revenue), 2) AS total_revenue,
       ROUND(1.0 * SUM(revenue) / COUNT(*), 2) AS revenue_per_visitor,
       ROUND(1.0 * SUM(revenue) / NULLIF(SUM(converted), 0), 2) AS avg_order_value,
       ROUND(100.0 * SUM(bounced) / COUNT(*), 2) AS bounce_rate_pct,
       ROUND(AVG(page_load_ms), 0) AS avg_load_ms
FROM ab_test
GROUP BY grp;

-- Q4: Lift, Variant vs Control
WITH k AS (
  SELECT grp,
         1.0 * SUM(converted) / COUNT(*) AS cr,
         1.0 * SUM(revenue) / COUNT(*) AS rpv
  FROM ab_test
  GROUP BY grp)
SELECT ROUND(100 * (v.cr - c.cr), 3) AS abs_lift_pp,
       ROUND(100 * (v.cr / c.cr - 1), 2) AS rel_conv_lift_pct,
       ROUND(v.rpv - c.rpv, 2) AS rpv_lift_usd,
       ROUND(100 * (v.rpv / c.rpv - 1), 2) AS rel_rpv_lift_pct
FROM k v
JOIN k c ON v.grp = 'Variant' AND c.grp = 'Control';

-- Q5: Z-statistic for two proportions (|z| > 1.96 means p < 0.05)
WITH s AS (
  SELECT SUM(CASE WHEN grp = 'Control' THEN 1 ELSE 0 END) AS n_c,
         SUM(CASE WHEN grp = 'Variant' THEN 1 ELSE 0 END) AS n_v,
         SUM(CASE WHEN grp = 'Control' THEN converted ELSE 0 END) AS x_c,
         SUM(CASE WHEN grp = 'Variant' THEN converted ELSE 0 END) AS x_v
  FROM ab_test),
p AS (
  SELECT *, 1.0 * (x_c + x_v) / (n_c + n_v) AS p_pool FROM s)
SELECT ROUND((1.0 * x_v / n_v - 1.0 * x_c / n_c) /
       SQRT(p_pool * (1 - p_pool) * (1.0 / n_c + 1.0 / n_v)), 4) AS z_stat
FROM p;

-- Q6: Funnel by group
SELECT grp,
       COUNT(*) AS sessions,
       SUM(CASE WHEN bounced = 0 THEN 1 ELSE 0 END) AS engaged,
       SUM(added_to_cart) AS added_to_cart,
       SUM(converted) AS purchased,
       ROUND(100.0 * SUM(added_to_cart) / COUNT(*), 2) AS cart_rate_pct,
       ROUND(100.0 * SUM(converted) / NULLIF(SUM(added_to_cart), 0), 2) AS cart_to_purchase_pct
FROM ab_test
GROUP BY grp;

-- Q7: Segment analysis, device x group
SELECT device, grp, COUNT(*) AS visitors,
       ROUND(100.0 * SUM(converted) / COUNT(*), 2) AS cr_pct,
       ROUND(1.0 * SUM(revenue) / COUNT(*), 2) AS rpv
FROM ab_test
GROUP BY device, grp
ORDER BY device, grp;

-- Q8: Lift by customer type (pivoted)
SELECT customer_type,
       ROUND(100.0 * SUM(CASE WHEN grp = 'Control' THEN converted END) / SUM(CASE WHEN grp = 'Control' THEN 1 END), 2) AS cr_control,
       ROUND(100.0 * SUM(CASE WHEN grp = 'Variant' THEN converted END) / SUM(CASE WHEN grp = 'Variant' THEN 1 END), 2) AS cr_variant,
       ROUND(100.0 * SUM(CASE WHEN grp = 'Variant' THEN converted END) / SUM(CASE WHEN grp = 'Variant' THEN 1 END)
           - 100.0 * SUM(CASE WHEN grp = 'Control' THEN converted END) / SUM(CASE WHEN grp = 'Control' THEN 1 END), 2) AS lift_pp
FROM ab_test
GROUP BY customer_type;

-- Q9: Daily trend + 7-day moving average of conversion rate
WITH d AS (
  SELECT visit_date, grp, 1.0 * SUM(converted) / COUNT(*) AS cr
  FROM ab_test
  GROUP BY visit_date, grp)
SELECT visit_date, grp, ROUND(100 * cr, 2) AS daily_cr_pct,
       ROUND(100 * AVG(cr) OVER (PARTITION BY grp ORDER BY visit_date
             ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS cr_7d_ma_pct
FROM d
ORDER BY visit_date, grp;

-- Q10: Cumulative conversion by day
WITH d AS (
  SELECT visit_date, grp, COUNT(*) AS n, SUM(converted) AS x
  FROM ab_test
  GROUP BY visit_date, grp)
SELECT visit_date, grp,
       ROUND(100.0 * SUM(x) OVER (PARTITION BY grp ORDER BY visit_date) /
             SUM(n) OVER (PARTITION BY grp ORDER BY visit_date), 2) AS cumulative_cr_pct
FROM d
ORDER BY visit_date, grp;

-- Q11: Revenue distribution buckets (buyers only)
SELECT grp,
       CASE WHEN revenue < 25 THEN '1: <$25'
            WHEN revenue < 50 THEN '2: $25-50'
            WHEN revenue < 100 THEN '3: $50-100'
            WHEN revenue < 200 THEN '4: $100-200'
            ELSE '5: $200+' END AS order_bucket,
       COUNT(*) AS orders, ROUND(SUM(revenue), 0) AS revenue
FROM ab_test
WHERE converted = 1
GROUP BY 1, 2
ORDER BY 2, 1;

-- Q12: Traffic sources ranked by conversion lift
WITH t AS (
  SELECT traffic_source,
         100.0 * SUM(CASE WHEN grp = 'Variant' THEN converted END) / SUM(CASE WHEN grp = 'Variant' THEN 1 END)
       - 100.0 * SUM(CASE WHEN grp = 'Control' THEN converted END) / SUM(CASE WHEN grp = 'Control' THEN 1 END) AS lift_pp
  FROM ab_test
  GROUP BY traffic_source)
SELECT traffic_source, ROUND(lift_pp, 2) AS lift_pp,
       RANK() OVER (ORDER BY lift_pp DESC) AS lift_rank
FROM t;

-- Q13: Guardrail metrics (load time and engagement)
SELECT grp, ROUND(AVG(page_load_ms), 0) AS avg_load_ms,
       ROUND(AVG(session_duration_sec), 1) AS avg_session_sec,
       ROUND(AVG(pages_viewed), 2) AS avg_pages
FROM ab_test
GROUP BY grp;

-- Q14: Incremental revenue projected to 100k visitors
WITH k AS (
  SELECT grp, 1.0 * SUM(revenue) / COUNT(*) AS rpv
  FROM ab_test
  GROUP BY grp)
SELECT ROUND((SELECT rpv FROM k WHERE grp = 'Variant') - (SELECT rpv FROM k WHERE grp = 'Control'), 2) AS rpv_lift,
       ROUND(100000 * ((SELECT rpv FROM k WHERE grp = 'Variant') - (SELECT rpv FROM k WHERE grp = 'Control')), 0) AS incremental_rev_per_100k_visitors;
```

### Run in Google Colab (Optional)

```python
import pandas as pd
import sqlite3

conn = sqlite3.connect("ab_testing.db")

query = """
-- paste any one query here
"""

df_res = pd.read_sql_query(query, conn)
display(df_res)
```

## Python Analysis

Python is used for data cleaning, exploration, and statistical analysis.

Main activities:

- Importing and understanding the data.
- Checking missing values and duplicate records.
- Cleaning and preparing the data.
- Performing Exploratory Data Analysis (EDA).
- Comparing Control and Variant groups.
- Calculating conversion rates and revenue metrics.
- Performing statistical hypothesis testing.
- Creating charts to understand the results.

**Libraries Used:**
- Pandas
- NumPy
- SciPy
- Matplotlib

## Live Dashboard
👉 [Interactive dashboard kholein](https://monuyadav202403146-lang.github.io/ab-testing-dashboard/)

[![A/B Test Dashboard](dashboard_all_pages.gif)](https://monuyadav202403146-lang.github.io/ab-testing-dashboard/)
## Power BI Dashboard

The Power BI dashboard provides an interactive view of the A/B Testing analysis. It helps compare the performance of the existing website design (Control) and the new website design (Variant).

<img width="1200" height="720" alt="dashboard_all_pages (1)" src="https://github.com/user-attachments/assets/cc8b06c0-7ff3-4a65-933d-9ab03437dac0" />

<img width="1200" height="720" alt="page2_statistical_analysis" src="https://github.com/user-attachments/assets/211dfa93-fde9-4b27-a663-bddf45401091" />

<img width="1200" height="720" alt="page3_segments" src="https://github.com/user-attachments/assets/42281e0d-2526-4824-aebb-fac07e76774a" />

<img width="1200" height="720" alt="page3_statistical_tests" src="https://github.com/user-attachments/assets/c3ee3f85-3e1b-4e20-9412-21981d2f7ac7" />





## Tools and Technologies

* Python (Data Cleaning, EDA and Statistical Testing)
* SQL (SQLite)
* Power BI
* Excel
* Pandas & NumPy
* SciPy
* Matplotlib
* Google Colab (to run SQL queries)
