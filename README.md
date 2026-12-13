# Hotel Booking Demand Analysis

An end-to-end, reproducible Business Analytics & Business Intelligence project analyzing **119,390 hotel booking records** across two Portuguese properties (**City Hotel** in Lisbon and **Resort Hotel** in the Algarve, July 2015 – August 2017) using **Python**, **SQL (SQLite)**, **Power BI**, and **automated SQA validation**.

---

## 1. Business Problem & Background

Hospitality operators face an ongoing revenue-management tension: maximizing occupancy and Average Daily Rate (ADR) across seasonal cycles while minimizing inventory spoilage from late cancellations and no-shows. Across this portfolio of **two distinct property models**—an urban **City Hotel** (`2.97` avg nights) and a seasonal leisure **Resort Hotel** (`4.32` avg nights)—**`37.08%` of all validated bookings (`44,198` reservations) failed to materialize**.

When guests cancel without sufficient lead-time buffer or deposit protection, properties suffer three compounding operational costs:
1. **Unrecovered Room Inventory:** Unsold room-nights when late cancellations cannot be resold at full ADR.
2. **Distorted Demand & Staffing Forecasts:** High raw booking counts in speculative channels (such as `Groups` at `61.11%` cancellation) inflate apparent demand.
3. **Channel Margin Compression:** Heavy reliance on third-party OTAs (`Online TA` = `47.32%` of volume) exposes the portfolio to both high cancellation risk (`36.76%`) and external commission fees.

---

## 2. Project Objectives

1. **Audit & Standardize Booking Data:** Replace raw, error-prone PMS logs with a clean, reproducible analytical dataset and documented data dictionary.
2. **Quantify Revenue Leakage:** Measure realized lodging revenue (`€25.99M`) against gross booked value lost to cancellations (`€16.72M`), separating uncollateralized losses (`€13.12M`) from `Non Refund` terms (`€3.60M`).
3. **Diagnose True Demand & Risk Drivers:** Correct multi-year calendar distortions, isolate channel/lead-time/market risk factors, and verify whether geographic patterns hold after controlling for deposit type.
4. **Deliver Decision-Ready Recommendations:** Translate verified statistical findings into concrete pricing, deposit, distribution, and guest-engagement actions while explicitly separating observed facts from scenario assumptions.

---

## 3. Analytical Stakeholders & Business Requirements

*Note: Because this project uses an anonymized public PMS dataset rather than live client interviews, the stakeholder requirements below define the real-world operational decisions this analysis is designed to support:*

| Stakeholder Function | Core Business Decisions Supported | Required Analytical Outputs |
| :--- | :--- | :--- |
| **Revenue Management** | Dynamic ADR pricing by season; overbooking buffer calibration | Year-normalized monthly demand & ADR curves; cancellation rates by lead-time window |
| **Distribution & Marketing** | Channel mix optimization (`Online TA` vs. `Direct` vs. `Groups`); market targeting | Realized vs. at-risk revenue by channel; domestic vs. international cancellation & loyalty metrics |
| **Front Office & Operations** | Staffing & housekeeping planning; pre-arrival confirmation workflows | Weeknight vs. weekend stay length by segment; engagement signals (`special_requests`) |
| **Finance & Audit** | Revenue leakage tracking; deposit policy compliance | Reconciliation of completed vs. canceled revenue; `Non Refund` deposit cancellation audit |

---

## 4. Key Business Questions

1. **Seasonality:** After adjusting for uneven multi-year coverage (`2015–2017`), which months genuinely drive peak booking volume versus peak ADR?
2. **Channel Economics:** Which acquisition channels deliver durable realized revenue versus disproportionate cancellation leakage?
3. **Operational Risk Drivers:** How strongly do booking lead time, deposit policy, guest engagement, and repeat loyalty predict cancellation propensity?
4. **Geographic Confounding:** Does domestic Portugal (`PRT`) exhibit elevated cancellation risk across all channels, or only because of `Non Refund` group blocks?
5. **Stay Patterns:** How do weeknight and weekend stay lengths differ between City Hotel and Resort Hotel guest segments?

---

## 5. Executive KPI Snapshot (`N = 119,208` Validated Bookings)

| KPI / Performance Metric | Portfolio Total | City Hotel | Resort Hotel |
| :--- | :---: | :---: | :---: |
| **Validated Bookings** | `119,208` | `79,162` | `40,046` |
| **Completed Stays (`Check-Out`)** | `75,010` | `46,084` | `28,926` |
| **Canceled Bookings (`Canceled` + `No-Show`)** | `44,198` | `33,078` | `11,120` |
| **Cancellation Rate** | **`37.08%`** | **`41.79%`** | **`27.77%`** |
| **Average Daily Rate (ADR — All Bookings)** | `€101.93` | `€105.44` | `€94.99` |
| **Realized ADR (Completed Stays Only)** | `€100.17` | `€106.04` | `€90.83` |
| **Average Length of Stay (Week / Weekend)** | `3.43n` | `2.97n` (`2.18` / `0.79`) | `4.32n` (`3.13` / `1.19`) |
| **Average Lead Time** | `104.1 days` | `109.9 days` | `92.7 days` |
| **Realized Lodging Revenue** | **`€25.99M`** | `€14.39M` | `€11.60M` |
| **Gross Revenue at Risk (Cancellations)** | **`€16.72M`** | `€10.88M` | `€5.84M` |
| **Gross Revenue Leakage %** | `39.15%` | `43.06%` | `33.49%` |
| **Repeated Guest Rate** | `3.15%` (`3,754`) | `2.50%` (`1,977`) | `4.44%` (`1,777`) |

> **Revenue Accounting Distinction:** Of the `€16.72M` gross booked value on canceled reservations, **`€13.12M` (`€13,122,900.09`) is completely uncollateralized** (`No Deposit` / `Refundable`), while **`€3.60M` (`€3,598,937.03`)** carries `Non Refund` terms (`14,493` bookings) where forfeited deposits may partially offset net losses.

---

## 6. Data Sources, Methodology & Architecture

- **Data Source:** *Hotel Booking Demand Datasets* (Antonio, Almeida & Nunes, 2019), covering arrivals from `2015-07-01` to `2017-08-31` (`119,390` raw rows x `32` columns). Full column definitions are documented in [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md).
- **Methodology:**
  1. **Data Cleaning (`src/data_cleaning.py`):** Removes `182` physically invalid rows (`180` zero-guest rows, `1` negative ADR `-6.38`, `1` erroneous ADR `5400.0`), imputes structural nulls (`0` nulls post-cleaning), standardizes `meal = 'Undefined'` to `'SC'`, and retains multi-room block duplicates (`31,980` rows) with an explicit sensitivity flag (`is_exact_duplicate_row`) rather than silently deleting valid group volume.
  2. **SQL Analytical Warehouse (`sql/*.sql`, `src/build_database.py`):** Loads `119,208` records into SQLite with `CHECK` constraints, indexes, a monthly performance view, and `12` analytical queries (CTEs, window functions, and confounding stratification).
  3. **Statistical Validation (`notebooks/01_hotel_booking_eda.ipynb`):** Applies non-parametric and contingency tests with **effect sizes** (`Chi-square` Cramér's `V`, `Mann-Whitney U` rank-biserial `r`) to separate practical significance from large-sample p-value inflation.
  4. **Automated SQA (`tests/test_data_pipeline.py`):** `7` unit and SQL-reconciliation tests run automatically via GitHub Actions CI.

```text
data/raw/hotel_bookings.csv (119,390 rows x 32 cols)
        │
        ▼
src/data_cleaning.py ──▶ data/processed/hotel_bookings_cleaned.csv (119,208 rows x 46 cols)
        │
        ├──▶ src/build_database.py + sql/*.sql ──▶ data/processed/hotel_bookings.db (12 SQL queries)
        ├──▶ src/eda_visualizations.py & notebooks/01_hotel_booking_eda.ipynb ──▶ reports/figures/*.png
        └──▶ powerbi/ (DAX measures & SQA remediation guide for .pbix)
```

---

## 7. Key Findings & Decision Connections

### 1. Seasonality Audit: Spring/Autumn Drives City Volume; August Drives Resort Pricing
![Seasonality Audit](reports/figures/01_seasonality_demand_and_adr.png)
- **Observed Finding:** Because July and August appear in `3` calendar years (`2015–2017`) while all other months appear in `2` years, naive monthly totals falsely inflate summer volume. Normalizing by observed years shows **City Hotel demand peaks in May (`4,111` bookings/mo), June (`3,943`/mo), and October (`3,797`/mo)**—not August (`2,989`/mo). Meanwhile, **Resort Hotel ADR peaks sharply in August at `€184.62`** (`3.8x` November's `€48.13`).
- **Business Decision:** City Hotel revenue managers should target corporate/conference yield optimization in April–June and September–October, whereas Resort Hotel should apply minimum-stay restrictions and peak pricing tiers specifically in July–August.

### 2. Channel Economics: Direct Delivers 15.4% Cancellation vs. 61.1% in Groups
![Channel Economics](reports/figures/02_market_segment_revenue_vs_risk.png)
- **Observed Finding:** `Online TA` generates the highest realized revenue (`€13.71M`) alongside **`€10.23M` in gross cancellations** (`36.76%` cancel rate). `Groups` loses more booked value (**`€2.80M`**) than it realizes (**`€1.87M`**) due to a **`61.11%` cancellation rate**. In contrast, `Direct` delivers a **`15.37%` cancellation rate**, **`€115.63` ADR**, and **`€4.10M` realized revenue**.
- **Business Decision:** Tighten contract attrition and deposit milestones for `Groups`, and prioritize direct-booking conversion perks (flexible check-in, breakfast/parking bundles) to capture higher-margin demand.

### 3. Operational Risk Drivers: Lead Time Horizon & Guest Engagement
![Cancellation Drivers](reports/figures/03_cancellation_drivers_lead_time_and_requests.png)
- **Observed Finding:** Cancellation rate increases **5.9x** across lead-time windows—from **`9.60%` (`0–7d`)** to **`57.01%` (`181+d`)** (Mann-Whitney `U = 2.28B`, `p < 1e-300`, **rank-biserial `r = 0.38`**). Bookings made `91+` days in advance represent **`€9.91M`** (`59.2%`) of gross revenue at risk (**`€7.04M` uncollateralized**). Meanwhile, guests submitting **`0` special requests (`58.9%` of volume)** cancel at **`47.77%`**, dropping to **`22.05%`** with `1` request and **`5.00%`** with `5` requests.
- **Business Decision:** Gate `91+d` bookings with automated pre-arrival reconfirmation checkpoints and modest refundable deposits, and prompt all guests within 48 hours of booking to register room/stay preferences.

### 4. Source Markets, Confounding Check & Stay Patterns
![Top Countries](reports/figures/04_top_countries_performance.png)
![Stay Patterns](reports/figures/05_stay_patterns_weekday_vs_weekend.png)
- **Observed Finding:** Domestic `PRT` accounts for `40.7%` of bookings (`48,482`) and `85.3%` of repeated guests (`3,201`), yet delivers only `21.32%` (`€5.54M`) of realized revenue because **`56.73%` cancel** (vs. `GBR` at `20.23%` cancel rate generating `€4.11M`). A multivariate stratification check (`sql/02_business_analysis_queries.sql`, `Q11`) proves `PRT` cancellation risk is **not** merely caused by `Non Refund` blocks: even within **`No Deposit` bookings**, `PRT` cancels far more than International guests across `Groups` (`56.95%` vs. `1.76%`) and `Offline TA/TO` (`44.88%` vs. `1.34%`).
- **Observed Stay Finding:** Resort Hotel guests stay **45% longer** (`4.32` nights vs. `2.97` nights at City Hotel), led by Families (`4.75n`) and Group/Other (`4.92n`), informing housekeeping schedules and multi-night leisure package design.

---

## 8. Data-Driven Recommendations & Addressable Impact

*To maintain analytical integrity, the table below separates verified **Observed Exposure** from illustrative **Scenario Assumptions** (exact net ROI requires live A/B testing of conversion elasticity and OTA commission rates not present in this dataset):*

| Priority | Proposed Action | Observed Baseline & Addressable Pool | Expected Mechanism & Key Assumptions |
| :---: | :--- | :--- | :--- |
| **1** | **Tiered deposits & T-30/T-14 reconfirmation gates for `91+d` bookings** | `51,100` bookings (`50.67%` cancel rate); **`€7.04M` uncollateralized** revenue at risk (`€9.91M` gross) | Releases speculative inventory earlier for short-lead demand (`0–7d` cancels at `9.60%`). *Assumes deposit friction does not offset booking volume.* |
| **2** | **Shift OTA share toward Direct via repeat-guest & value-add perks** | `Online TA`: `€23.93M` gross value, `36.76%` cancel rate (`€10.23M` lost) vs. `Direct` `15.37%` cancel rate | **Illustrative sensitivity:** Shifting `10%` of `Online TA` gross volume (`€2.39M`) to `Direct` retention behavior corresponds to **`€511.9K` gross retained value over 26 months** (`~€236K/yr`), *before* OTA commission savings. |
| **3** | **Audit `Non Refund` PMS workflow & enforce `Groups` attrition** | `Non Refund`: `99.36%` canceled (`€3.60M`); `Groups`: `61.11%` canceled (`€2.80M` lost > `€1.87M` realized) | Clarifies whether `Non Refund` cancellations reflect uncollected agency blocks vs. forfeited deposits, and prevents speculative group holds. |
| **4** | **Post-booking preference capture (`48h` automated prompt)** | `70,199` bookings with `0` special requests cancel at `47.77%` (`€11.52M` gross risk) vs. `22.05%` with `1` request | Increases psychological commitment and upsell opportunity. *Note: correlation does not guarantee full causal reduction.* |

---

## 9. Data Limitations & Future Opportunities

### Explicit Data & Analytical Limitations
- **Missing Room Capacity & Cost Data:** Total available rooms, operating costs, and OTA commission percentages are absent from the PMS extract, so **Occupancy %**, **RevPAR**, and **Net Profit** cannot be calculated.
- **Uneven Temporal Window:** Data spans `26` months (`2015-07` to `2017-08`), requiring year-count normalization for monthly comparisons.
- **No Unique `booking_id`:** Multi-room `Groups` / `Offline TA/TO` blocks appear as `31,980` exact duplicate rows (`is_exact_duplicate_row = 1` enables transparent sensitivity checks: `37.08%` overall vs. `27.52%` deduplicated).
- **Reverse Causality & Target Leakage:** `assigned_room_type != reserved_room_type` (`5.41%` cancel rate) reflects check-in operational timing rather than upgrade retention; `reservation_status` and `reservation_status_date` have `100%` target leakage and must be excluded from ML models.

### Future Improvement Roadmap
1. **Complete Power BI Desktop Refresh:** Apply [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax) using [`powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md`](powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md) and update `Hotels_Demand_Analysis.png`.
2. **Leakage-Free Cancellation Propensity Model:** Train a calibrated classifier (Logistic Regression / Gradient Boosting excluding post-booking fields) to score daily arrival cohorts for targeted overbooking and reconfirmation outreach.
3. **PMS Enrichment & Controlled Experimentation:** Join room inventory capacity and OTA commission tables, and A/B test T-30 reconfirmation / refundable deposit gates on `91+d` bookings.

---

## 10. Power BI Dashboard & QA Status

![Power BI Dashboard](powerbi/Hotels_Demand_Analysis.png)

> **QA Audit Note:** During the portfolio SQA review of [`powerbi/Hotel Booking Demand Analysis.pbix`](powerbi/Hotel%20Booking%20Demand%20Analysis.pbix), several visual/measure defects were identified in the legacy screenshot above (e.g., *Cancellation Count* labeled as *Cancellation Rate*, total bookings plotted instead of repeated guests for `PRT`, and non-chronological month sorting). The existing screenshot is preserved here per project baseline while all **corrected DAX measures** and a **step-by-step Power BI Desktop remediation checklist** are provided in [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax) and [`powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md`](powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md).

---

## Repository Structure & Quickstart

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
│   ├── Hotels_Demand_Analysis.png              # Legacy Power BI dashboard screenshot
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

```bash
pip install -r requirements.txt
python -m src.run_pipeline
python -m unittest discover -s tests -v
```
