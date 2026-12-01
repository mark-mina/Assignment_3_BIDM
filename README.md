# Egypt Retail - Executive BI Dashboard

**BIDM Section 5 - Assignment 3: Build & Deploy an Executive BI Dashboard**

| | |
|---|---|
| **Student** | Mark Mina Sidhom Farid |
| **Seat number** | 29671 |
| **Course** | Business Intelligence & Data Mining (BIDM) |

> **Live app:** `https://<your-app-name>.streamlit.app`  *(replace with your Streamlit Community Cloud URL after deploying)*
> **Interactive HTML report (GitHub Pages option):** `https://<your-github-user>.github.io/bidm-bi-app/`

An interactive Streamlit dashboard that lets an executive slice, dice, roll up and drill down
across **Branch, Category, Channel and Date** for a five-branch Egyptian retailer, with live KPI deltas,
automated business alerts and CSV export.

## Screenshots

*Static previews rendered from the same dataset. Replace them with real screenshots of the deployed app if you prefer.*

![Executive overview](docs/preview_dashboard.png)
![OLAP pivot and alert](docs/preview_olap.png)
![Marketing ROI](docs/preview_roi.png)

## What the app does

| Requirement | Implementation |
|---|---|
| Clean business dataset in `data/`, relative path, cached | `data/egypt_retail_sales.csv` (25,435 rows, 2.3 MB) loaded with `Path(__file__).parent` and `@st.cache_data` |
| 3+ sidebar filters with empty-state handling | Date range, Branch, Category, Sales channel (+ comparison mode and margin-target slider). `if filtered.empty: st.warning(...); st.stop()` |
| 3-5 KPI cards with deltas or targets | Revenue and Profit (YoY %), Margin (vs target), ROAS (YoY), Customer rating (vs 4.0 target) |
| 3+ interactive Plotly visuals | Dual-axis trend, ranked bar, channel donut, **sunburst drill-down**, pivot heatmap, box plot, **bubble scatter with OLS trendline**, ROAS bars |
| Automated insight callout | Rule-based alerts (margin vs target, rating below 4.0, top performer, month-over-month momentum) |
| Filtered CSV download | `st.download_button` for the filtered rows and for the branch scorecard |
| Scorecard | `st.column_config` with `ProgressColumn`, `NumberColumn` and `LineChartColumn` sparklines |

### How the dashboard maps to the five OLAP operations

| OLAP operation | Where to see it |
|---|---|
| **Slice** | Pick a single Branch (or Category / Channel) in the sidebar |
| **Dice** | Select several values on two or more filters at once |
| **Roll-up** | Monthly trend (days rolled up to months); Branch scorecard |
| **Drill-down** | Click through the sunburst: Branch > Category > Channel |
| **Pivot** | "Cell value" selector rotates the Branch x Category cube between revenue, margin and rating |

The design follows the HOLAP pattern from the lecture: headline KPIs come from aggregated summaries and the
drill-down tab exposes the underlying relational rows.

## Dataset

`data/egypt_retail_sales.csv` is a **simulated, seeded and reproducible** dataset
(`python scripts/generate_data.py`, seed 29671). It models Egyptian retail patterns: Friday/Saturday weekends,
Ramadan and Eid effects, a White Friday spike, steady growth, and a customer-service problem in Giza Electronics
in Q1 2026. Totals are calibrated to the lecture scenario (EGP 48.69M across 2025-01-01 to 2026-06-30).
Because it is simulated, treat the conclusions as an illustration of the method, not as facts about a real company.

| Column | Meaning |
|---|---|
| `Order_Date` | Transaction date |
| `Branch`, `Governorate` | Cairo, Alexandria, Giza, New Capital, Mansoura |
| `Category` | Electronics, Home Appliances, Groceries, Fashion, Beauty & Care |
| `Channel` | In-Store, Online, Mobile App |
| `Orders`, `Units` | Volume for the day / branch / category / channel |
| `Revenue_EGP`, `Cost_EGP`, `Marketing_Spend_EGP`, `Profit_EGP` | Money columns (profit is after marketing) |
| `Discount_Pct`, `Avg_Rating` | Average discount and customer rating (1-5) |

## Key insights (H1 2026, all branches)

- Revenue **EGP 17.05M (+14.1% YoY)**, net profit **EGP 4.37M (+13.6% YoY)**, margin **25.7%**, 1.7 pts above the 24% target.
- **Cairo** is the largest branch (29% of revenue). **New Capital** has the best margin (27.3%) and rating (4.50).
- **Giza - Electronics** had a rating of **3.63** and a margin of **13.1%** in Q1 2026, versus 4.14 and 18.7% in Q1 2025. It recovered in Q2 (4.14 and 18.9%).
- **In-Store** earns **16.7x ROAS** against 6.7x for Online and 7.1x for the Mobile App.
- **Beauty & Care (42%)** and **Fashion (37%)** carry the highest margins; **Groceries (15%)** and **Electronics (20%)** the lowest.

## Business recommendations

1. **Make the Giza Electronics recovery permanent.** Q1 2026 cost roughly EGP 21K of profit relative to last year's margin on EGP 0.38M of sales. Audit delivery and warranty handling, and keep an alert for any Branch x Category slice rated below 4.0.
2. **Rebalance the marketing mix.** In-Store returns about 2.4x the revenue per EGP of marketing compared with digital channels. Test moving a small share of Online budget into in-store promotions and loyalty offers, then measure the marginal return before scaling. ROAS is an average, so this is a test, not a guaranteed gain.
3. **Lean into high-margin categories.** Bundle Beauty & Care and Fashion into Electronics and Grocery baskets, and plan inventory for Eid and White Friday, where the data shows the sharpest category spikes.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Optional helper scripts (the preview script also needs `matplotlib`):

```powershell
python scripts/generate_data.py     # rebuild the dataset
python scripts/build_report.py      # rebuild index.html (GitHub Pages report)
python scripts/make_previews.py     # rebuild docs/*.png
```

## Deploy

**Streamlit Community Cloud:** sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub, click *Create app*,
choose this repository, branch `main`, main file `app.py`, then *Deploy*. Every `git push` redeploys automatically.

**GitHub Pages (static report):** Repository *Settings > Pages > Branch: main / root*. The interactive report is `index.html`.

## Repository structure

```
app.py                   Streamlit dashboard
index.html               Standalone interactive Plotly report (GitHub Pages)
requirements.txt         Cloud dependencies
.streamlit/config.toml   Dark executive theme
.gitignore               Blocks .venv/, __pycache__/, .env secrets
data/                    egypt_retail_sales.csv
scripts/                 Data generator, report builder, preview renderer
docs/                    README images
```

---
*Mark Mina Sidhom Farid - Seat 29671 - BIDM Section 5*
