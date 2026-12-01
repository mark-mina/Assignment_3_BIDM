# Egypt Retail Executive BI Dashboard

**BIDM Section 5 · Assignment 3**
**Student:** Mark Mina Sidhom Farid · **Seat:** 29671

This project presents an executive dashboard for a simulated five-branch Egyptian retailer. It explores sales, profit, customer ratings, and marketing performance across branch, category, channel, and date.

## Project links

- [Open the live Streamlit dashboard](https://assignment3bidm-gbcs2b3bkko4v7svphc5p9.streamlit.app/)
- [Open the interactive HTML report](https://mark-mina.github.io/Assignment_3_BIDM/)

The Streamlit dashboard is the full interactive application. The HTML report is a standalone, interactive summary for viewing the charts in a browser.

## What to explore

- **Executive overview:** headline KPIs, monthly revenue and margin, category rankings, and channel mix.
- **OLAP drill-down:** explore revenue from branch to category to channel, pivot branch/category results, and compare margin distributions.
- **Marketing ROI:** compare marketing spend with revenue and inspect return on ad spend by channel and category.
- **Scorecard and data:** compare branch performance and download the filtered records or scorecard as CSV.

Use the sidebar to filter by date, branch, category, and sales channel. KPI comparisons can use the same period last year or the previous period. The margin target can also be adjusted.

## Dataset and interpretation

The dashboard uses `data/egypt_retail_sales.csv`, a seeded simulated dataset with 25,435 rows covering 2025-01-01 through 2026-06-30. It models five branches, five product categories, and three sales channels. Because the data is simulated, the patterns and recommendations below illustrate the analysis method; they are not claims about a real retailer.

| Field | Meaning |
|---|---|
| `Order_Date`, `Branch`, `Governorate` | Transaction date and branch location |
| `Category`, `Channel` | Product category and sales channel |
| `Orders`, `Units` | Order and unit volume |
| `Revenue_EGP`, `Cost_EGP`, `Marketing_Spend_EGP`, `Profit_EGP` | Financial measures in Egyptian pounds; profit is after marketing spend |
| `Discount_Pct`, `Avg_Rating` | Average discount and customer rating from 1 to 5 |

The default view covers H1 2026, allowing comparison with H1 2025.

## Selected findings from the default view

- Revenue is **EGP 17.05M (+14.1% year over year)** and net profit is **EGP 4.37M (+13.6%)**. Profit margin is **25.7%**, above the 24% reference target.
- Cairo contributes the largest share of revenue. New Capital has the highest margin and customer rating.
- Giza Electronics shows a customer-rating and margin decline in Q1 2026 compared with Q1 2025, followed by a recovery in Q2 2026.
- In-Store has higher average revenue per EGP of marketing spend than Online or Mobile App in this dataset. This is an association in simulated data, not proof that shifting budget will cause the same result.
- Beauty & Care and Fashion have the highest category margins; Groceries and Electronics have the lowest.

## Run locally

Requires Python and the packages listed in `requirements.txt`.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Repository contents

- `app.py` — Streamlit dashboard
- `index.html` — standalone interactive HTML report
- `data/egypt_retail_sales.csv` — simulated dataset
- `.streamlit/config.toml` — Streamlit theme and server settings
- `requirements.txt` — Python dependencies
