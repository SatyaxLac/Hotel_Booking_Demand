# Hotel Booking Demand Analysis

An end-to-end, reproducible Business Analytics & Business Intelligence project analyzing **119,390 hotel booking records** across two Portuguese properties (**City Hotel** and **Resort Hotel**, July 2015 – August 2017) using **Python**, **SQL (SQLite)**, **Power BI**, and **automated SQA validation**.

---

## Executive KPI Snapshot (Validated Dataset: `N = 119,208`)

| Metric | Portfolio Total | City Hotel | Resort Hotel |
| :--- | :---: | :---: | :---: |
| **Validated Bookings** | `119,208` | `79,162` | `40,046` |
| **Completed Stays (`Check-Out`)** | `75,010` | `46,084` | `28,926` |
| **Canceled Bookings (`Canceled` + `No-Show`)** | `44,198` | `33,078` | `11,120` |
| **Cancellation Rate** | **`37.08%`** | **`41.79%`** | **`27.77%`** |
| **Average Daily Rate (ADR)** | `€101.93` | `€105.44` | `€94.99` |
| **Average Length of Stay** | `3.43 nights` | `2.97 nights` | `4.32 nights` |
| **Average Lead Time** | `104.1 days` | `109.9 days` | `92.7 days` |
| **Realized Revenue (Completed Stays)** | **`€25.99M`** | `€14.39M` | `€11.60M` |
| **Revenue Lost to Cancellations (Gross Risk)** | **`€16.72M`** | `€10.88M` | `€5.84M` |
| **Repeated Guest Rate** | `3.15%` (`3,754`) | `2.50%` (`1,977`) | `4.44%` (`1,777`) |

> **Revenue Accounting Note:** Of the `€16.72M` gross revenue at risk, **`€13.12M`** comes from `No Deposit` / `Refundable` cancellations (zero deposit protection), while **`€3.60M`** comes from `Non Refund` cancellations (`14,493` bookings) where forfeited deposits may partially offset net losses.

---

## Business Problem

Hotels lose substantial revenue and operational efficiency when high booking volumes mask heavy cancellation leakage. This project answers key revenue and operations questions:

1. **True Seasonality:** After adjusting for uneven multi-year calendar coverage (July–August appear in 3 years; all other months in 2 years), which months genuinely drive peak demand and pricing?
2. **Channel Economics:** Which market segments generate profitable realized revenue versus high cancellation leakage?
3. **Cancellation Drivers:** How do lead time, deposit policy, guest engagement (special requests), and loyalty impact cancellation probability?
4. **Geographic Performance:** How do domestic (`PRT`) vs. international source markets compare in booking volume, loyalty, and realized revenue?
5. **Stay Behavior:** How do weekday and weekend stay lengths differ across properties and guest segments?

---

## Project Architecture

```text
data/raw/hotel_bookings.csv (119,390 rows x 32 cols)
        │
        ▼
src/data_cleaning.py
  • Removes 182 invalid rows (180 zero-guest, 1 negative ADR, 1 ADR=5400 outlier)
  • Imputes structural nulls (children, country, agent, company)
  • Flags block-booking duplicates & engineers revenue/stay/date features
        │
        ├──▶ data/processed/hotel_bookings_cleaned.csv (119,208 rows)
        │
        ├──▶ src/build_database.py + sql/*.sql
        │      └──▶ data/processed/hotel_bookings.db (SQLite + 10 validated queries)
        │
        ├──▶ src/eda_visualizations.py & notebooks/01_hotel_booking_eda.ipynb
        │      └──▶ reports/figures/*.png (5 publication-grade charts)
        │
        └──▶ powerbi/ (DAX measures & SQA remediation guide for .pbix)
```

---

## Key Analytical Findings (Python & SQL Verified)

### 1. Seasonality Audit: Spring/Autumn Drives City Volume; August Drives Resort Pricing
![Seasonality Audit](reports/figures/01_seasonality_demand_and_adr.png)
- **City Hotel** demand actually peaks in **May (`4,111` bookings/mo)**, **June (`3,943`/mo)**, and **October (`3,797`/mo)**—not August (`2,989`/mo)—once uneven 2-year vs. 3-year coverage is normalized.
- **Resort Hotel** maintains steady volume from April to October (`1,522–1,805` bookings/mo) while **August ADR surges to `€184.62`** (`3.8x` November's `€48.13`).

### 2. Channel Economics: Direct Delivers 15.4% Cancellation vs. 61.1% in Groups
![Channel Economics](reports/figures/02_market_segment_revenue_vs_risk.png)
- **Online TA** generates the most realized revenue (**`€13.71M`**) but suffers **`€10.23M` in lost revenue** (`36.76%` cancellation rate).
- **Groups** loses more revenue (**`€2.80M`**) than it realizes (**`€1.87M`**) due to a **`61.11%` cancellation rate**.
- **Direct** is the highest-quality acquisition channel: **`15.37%` cancellation rate**, **`€115.63` ADR**, and **`€4.10M` realized revenue**.

### 3. Operational Drivers: Lead Time & Guest Engagement
![Cancellation Drivers](reports/figures/03_cancellation_drivers_lead_time_and_requests.png)
- **Lead Time:** Cancellation rate jumps **5.9x** from **`9.60%` (`0–7 days`)** to **`57.01%` (`181+ days`)** (Mann-Whitney U `p < 1e-300`, rank-biserial effect size `r = 0.38`; Hotel × Cancellation Cramér's `V = 0.14`).
- **Special Requests:** Bookings with `0` special requests cancel at **`47.77%`**, falling to **`22.05%`** (`1` request) and **`5.00%`** (`5` requests).
- **Repeated Guests:** Cancel at **`14.65%`** vs. **`37.81%`** for first-time guests.

### 4. Source Markets & Stay Patterns
![Top Countries](reports/figures/04_top_countries_performance.png)
![Stay Patterns](reports/figures/05_stay_patterns_weekday_vs_weekend.png)
- **Portugal (`PRT`)** represents `40.7%` of bookings (`48,482`) and `85.3%` of repeated guests (`3,201`), but cancels at **`56.73%`**—so `GBR` (`€4.11M` realized at `20.23%` cancel rate) nearly rivals `PRT`'s realized revenue (`€5.54M`) on one-fourth the volume. Importantly, a multivariate confounding check (`No Deposit` bookings only) confirms domestic `PRT` cancellations remain dramatically higher even without `Non Refund` blocks (e.g., `No Deposit` `Groups`: `56.95%` `PRT` vs. `1.76%` International; `Offline TA/TO`: `44.88%` vs. `1.34%`).
- **Stay Duration:** Resort guests stay **45% longer** on average (`4.32` nights vs. `2.97` nights at City Hotel), led by Families (`4.75n`) and Group/Other (`4.92n`).

---

## Business Recommendations

1. **Gate Long-Lead Bookings (`91+d`):** Add refundable partial deposits and automated T-30 / T-14 reconfirmation workflows to protect **`€9.91M`** in at-risk revenue (`91–180d` and `181+d` buckets).
2. **Shift Share from OTAs & Tightly Govern `Groups`:** Incentivize direct bookings (`15.4%` cancel rate) and enforce attrition schedules on `Groups` blocks (`61.1%` cancel rate).
3. **Audit `Non Refund` PMS Accounting & `PRT` Overbooking:** Investigate the **`99.36%`** cancellation rate on `Non Refund` records (`14,493 / 14,586`) and calibrate domestic overbooking buffers.
4. **Capture Post-Booking Special Requests:** Prompt guests within 48 hours of booking to register room/parking/arrival preferences, halving cancellation propensity.

For full stakeholder quantification, data definitions, and SQA findings, see [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md), [`reports/BUSINESS_RECOMMENDATIONS.md`](reports/BUSINESS_RECOMMENDATIONS.md), and [`reports/QA_AUDIT_REPORT.md`](reports/QA_AUDIT_REPORT.md).

---

## Power BI Dashboard & QA Status

![Power BI Dashboard](powerbi/Hotels_Demand_Analysis.png)

> **QA Audit Note:** During the portfolio SQA review of [`powerbi/Hotel Booking Demand Analysis.pbix`](powerbi/Hotel%20Booking%20Demand%20Analysis.pbix), several metric/visual defects were identified in the legacy screenshot above (e.g., *Cancellation Count* labeled as *Cancellation Rate*, total bookings plotted instead of repeated guests for `PRT`, and non-chronological month sorting). The existing screenshot is preserved here per project baseline while all **corrected DAX measures** and a **step-by-step Power BI Desktop fix checklist** are documented in:
> - [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax)
> - [`powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md`](powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md)

---

## Repository Structure

```text
├── .github/workflows/ci.yml                    # Automated CI running pipeline & SQA tests
├── data/
│   ├── raw/hotel_bookings.csv                  # Source dataset (119,390 rows x 32 cols)
│   └── processed/                              # Generated cleaned CSV & SQLite DB
├── docs/
│   └── DATA_DICTIONARY.md                      # 46-column schema & KPI definitions
├── notebooks/
│   └── 01_hotel_booking_eda.ipynb              # Executed, locally reproducible EDA notebook
├── powerbi/
│   ├── Hotel Booking Demand Analysis.pbix      # Power BI Desktop workbook
│   ├── Hotels_Demand_Analysis.png              # Current Power BI dashboard screenshot
│   ├── dax_measures.dax                        # Corrected DAX measures library
│   └── POWERBI_AUDIT_AND_FIX_GUIDE.md          # Visual QA audit & remediation guide
├── reports/
│   ├── figures/                                # 5 Python-generated analytical PNG charts
│   ├── BUSINESS_RECOMMENDATIONS.md             # Stakeholder action plan
│   └── QA_AUDIT_REPORT.md                      # Senior BA / DA / SQA audit & reconciliation
├── sql/
│   ├── 01_schema_and_validation.sql            # SQLite schema, constraints, indexes & view
│   └── 02_business_analysis_queries.sql        # 12 analytical SQL queries (CTEs, window functions)
├── src/
│   ├── data_cleaning.py                        # Modular cleaning & feature engineering
│   ├── build_database.py                       # SQLite loader & SQL query runner
│   ├── eda_visualizations.py                   # Chart generator
│   └── run_pipeline.py                         # One-command pipeline entrypoint
├── tests/
│   └── test_data_pipeline.py                   # Automated SQA unit & reconciliation tests
├── LICENSE
└── requirements.txt
```

---

## Reproducibility & Quickstart

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the full pipeline (data cleaning -> SQLite DB + 10 SQL queries -> 5 PNG figures)
python -m src.run_pipeline

# 3. Run the automated SQA test suite (7 tests covering cleaning, SQL parity, and outputs)
python -m unittest discover -s tests -v
```

### Data Source & Attribution
Dataset: *Hotel Booking Demand Datasets* by Antonio, Almeida, and Nunes (2019), *Data in Brief*, 22, 41–49.
