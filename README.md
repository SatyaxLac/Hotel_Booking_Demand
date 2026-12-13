# Hotel Booking Demand Analysis

![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQL-SQLite3-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/BI-Power%20BI-F2C811?style=flat-square&logo=powerbi&logoColor=black)
[![CI](https://github.com/SatyaxLac/Hotel_Booking_Demand/actions/workflows/ci.yml/badge.svg)](https://github.com/SatyaxLac/Hotel_Booking_Demand/actions/workflows/ci.yml)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

---

## Executive Summary

This project analyzes **119,390 hotel booking records** across two Portuguese properties—an urban **City Hotel** (Lisbon) and a seasonal **Resort Hotel** (Algarve)—covering arrivals from **July 2015 to August 2017**. Using an automated **Python** cleaning pipeline, a relational **SQLite** warehouse (`12` analytical queries), statistical hypothesis testing, and **Power BI** reporting, the analysis uncovers why **`37.08%` of bookings (`44,198` reservations)** cancel and quantifies **`€16.72M` in gross revenue at risk** alongside **`€25.99M` in realized lodging revenue**.

Key diagnostic insights include correcting an uneven multi-year calendar bias (revealing City Hotel demand actually peaks in **May** and **October**, not August), proving domestic Portugal (`PRT`) cancellation risk persists even on `No Deposit` bookings, and isolating **lead time (`91+` days)** and **channel mix (`Groups` vs. `Direct` vs. `Online TA`)** as the primary operational levers to protect revenue.

---

## Business Problem

Hospitality revenue depends on selling perishable room-nights at optimal rates. Across this portfolio, high booking volume masks severe revenue leakage:

- **High Cancellation Attrition:** `41.79%` of City Hotel bookings and `27.77%` of Resort Hotel bookings fail to convert into completed stays.
- **Unprotected Inventory Holds:** Long-lead reservations (`91+` days) and speculative `Groups` blocks tie up rooms for months before canceling—often too late to resell at full Average Daily Rate (ADR).
- **Channel Economics Imbalance:** Nearly half of all demand (`47.32%`) flows through `Online TA`, exposing properties to both `36.76%` cancellations and third-party commissions, while `Direct` bookings cancel at less than half that rate (`15.37%`).

---

## Project Objectives

1. **Build a Reproducible Data Pipeline:** Replace ad-hoc raw CSV exploration with a tested Python pipeline that cleans anomalies, standardizes categories, and exports an analytical dataset and SQLite database.
2. **Quantify Financial Exposure:** Measure realized lodging revenue against gross revenue lost to cancellations, separating uncollateralized losses (`No Deposit`/`Refundable`) from `Non Refund` terms.
3. **Eliminate Reporting Distortions:** Normalize uneven `2015–2017` monthly coverage and preserve block-booking rows with explicit duplicate sensitivity flags.
4. **Deliver Decision-Ready Recommendations:** Connect verified statistical drivers (lead time, channel, market origin, special requests, seasonality) to concrete revenue and operations actions.
5. **Audit & Document BI Reporting:** Benchmark the existing Power BI workbook (`.pbix`) against SQA standards and provide corrected DAX measures and visual specifications.

---

## Business Questions

1. **True Seasonality:** After adjusting for uneven multi-year coverage (`2015–2017`), which months drive peak demand versus peak ADR at each property?
2. **Channel Economics:** Which market segments generate durable realized revenue versus high cancellation leakage?
3. **Cancellation Drivers:** How strongly do lead time, deposit policy, repeat loyalty, and special requests relate to cancellation probability?
4. **Geographic Confounding:** Does domestic Portugal (`PRT`) cancel at `56.73%` across all segments, or only because of `Non Refund` group blocks?
5. **Stay Behavior:** How do weeknight and weekend stay lengths differ across City Hotel and Resort Hotel guest segments?

---

## Dataset Description and Source

- **Source:** *Hotel Booking Demand Datasets* — Antonio, Almeida, and Nunes (2019), *Data in Brief*, 22, 41–49 ([`data/raw/hotel_bookings.csv`](data/raw/hotel_bookings.csv)).
- **Raw Volume:** `119,390` rows × `32` columns covering arrivals from `2015-07-01` to `2017-08-31`.
- **Validated Dataset:** `119,208` rows × `46` columns (`32` raw + `14` engineered features and QA flags).
- **Schema Documentation:** Full column-level definitions, units, and business rules are maintained in [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md).
- **Privacy:** The source authors anonymized the data before publication. It contains no guest names, contact details, or hotel identifiers; `agent` and `company` are numeric IDs.
- **License & Attribution:** The dataset was published open access with the *Data in Brief* article ([DOI: 10.1016/j.dib.2018.11.126](https://doi.org/10.1016/j.dib.2018.11.126)) and is commonly redistributed under **CC BY 4.0**, which permits redistribution with attribution. The copy here is included unmodified for reproducibility, with the citation above. The MIT [`LICENSE`](LICENSE) covers this repository's code and documentation only, not the dataset.

---

## Tools and Technologies

| Layer | Technologies Used | Purpose in Project |
| :--- | :--- | :--- |
| **Data Processing & Statistics** | Python 3.13, `pandas`, `numpy`, `scipy` | Modular cleaning, feature engineering, Chi-square & Mann-Whitney U tests with effect sizes |
| **Database & Querying** | SQLite 3, ANSI SQL (`sql/*.sql`) | Constrained schema, indexes, summary view, CTEs, window functions (`RANK`, `SUM OVER`) |
| **Visualization & Reporting** | `matplotlib`, Jupyter Notebook, Power BI (`.pbix`, DAX) | Publication-grade Python charts, executed EDA notebook, audited DAX measure library |
| **Quality Assurance & CI** | `unittest`, GitHub Actions (`.github/workflows/ci.yml`) | Automated data invariants, revenue identity checks, and 1:1 Python-to-SQL reconciliation |

---

## Project Workflow

```text
data/raw/hotel_bookings.csv (119,390 rows × 32 cols)
        │
        ▼
[1] src/data_cleaning.py
    • Removes 182 invalid records; imputes structural nulls; engineers revenue & date features
        │
        ├──▶ data/processed/hotel_bookings_cleaned.csv (119,208 rows × 46 cols)
        │
        ├──▶ [2] src/build_database.py + sql/*.sql
        │        └──▶ data/processed/hotel_bookings.db (12 validated analytical queries)
        │
        ├──▶ [3] src/eda_visualizations.py & notebooks/01_hotel_booking_eda.ipynb
        │        └──▶ reports/figures/*.png (5 verified charts)
        │
        └──▶ [4] tests/test_data_pipeline.py & powerbi/
                 └──▶ 7 automated SQA checks + Power BI DAX & remediation guide
```

---

## Data Cleaning and Preprocessing

All preprocessing rules are implemented reproducibly in [`src/data_cleaning.py`](src/data_cleaning.py) and audited in [`reports/QA_AUDIT_REPORT.md`](reports/QA_AUDIT_REPORT.md):

| Rule / Issue Detected | Volume Affected | Treatment Applied | Rationale |
| :--- | :---: | :--- | :--- |
| Zero-guest rows (`adults + children + babies == 0`) | `180` rows | Removed | Physically invalid occupancy records |
| Negative ADR (`adr = -6.38`) | `1` row | Removed | Invalid lodging rate |
| Extreme ADR outlier (`adr = 5400.0`) | `1` row | Removed | Data-entry error (>10× next highest rate) |
| Missing `children` | `4` rows | Imputed to `0` (`int`) | No children recorded |
| Missing `country` | `488` rows | Imputed to `'Unknown'` | Preserves records for portfolio totals |
| Missing `agent` / `company` | `16,340` / `112,593` | Imputed to `0` (`int`) | Indicates direct/non-corporate booking |
| `meal == 'Undefined'` | `1,169` rows | Standardized to `'SC'` | Matches Self-Catering per dataset specification |
| Exact duplicate rows (`booking_id` absent) | `31,980` rows (cleaned) | Retained + flagged (`is_exact_duplicate_row`) | Multi-room `Groups`/`Offline TA/TO` blocks appear identical; blind deduplication skews cancel rate from `37.08%` to `27.52%` |

---

## Analysis Methodology

1. **Year-Count Normalization:** Because `2015` covers Jul–Dec (`6` months), `2016` covers Jan–Dec (`12` months), and `2017` covers Jan–Aug (`8` months), July and August appear `3` times while all other months appear `2` times. Monthly demand is normalized by observed years (`AVG(monthly_bookings)`) in both SQL (`Q2`) and Python.
2. **Revenue Accounting Model:** Computed `estimated_revenue = adr * total_nights`, splitting into `realized_revenue` (`is_canceled = 0`) and `revenue_lost_to_cancellation` (`is_canceled = 1`), then stratified by `deposit_type` to distinguish uncollateralized risk (`€13.12M`) from `Non Refund` cancellations (`€3.60M`).
3. **Confounding Stratification:** Evaluated `PRT` vs. International cancellation rates strictly within `No Deposit` bookings (`sql/02_business_analysis_queries.sql`, `Q11`) to separate geographic risk from `Non Refund` group blocks.
4. **Effect-Size Hypothesis Testing:** Paired `Chi-square` (`Hotel × Cancellation`) and `Mann-Whitney U` (`Lead Time`) tests with **Cramér's `V`** and **rank-biserial `r`** so large-sample significance (`N = 119,208`) is backed by practical magnitude.
5. **Leakage & Bias Controls:** Flagged `reservation_status` / `reservation_status_date` (`100%` target leakage) and `has_room_type_change` (check-in reverse causality) so neither is misinterpreted as a causal driver.

---

## Key Performance Indicators

| KPI | Portfolio Total | City Hotel | Resort Hotel |
| :--- | :---: | :---: | :---: |
| **Validated Bookings** | `119,208` | `79,162` | `40,046` |
| **Completed Stays (`Check-Out`)** | `75,010` | `46,084` | `28,926` |
| **Canceled Bookings (`Canceled` + `No-Show`)** | `44,198` | `33,078` | `11,120` |
| **Cancellation Rate** | **`37.08%`** | **`41.79%`** | **`27.77%`** |
| **Average Daily Rate (ADR — All Bookings)** | `€101.93` | `€105.44` | `€94.99` |
| **Realized ADR (Completed Stays)** | `€100.17` | `€106.04` | `€90.83` |
| **Average Stay Length (Week / Weekend)** | `3.43n` | `2.97n` (`2.18` / `0.79`) | `4.32n` (`3.13` / `1.19`) |
| **Average Lead Time** | `104.1 days` | `109.9 days` | `92.7 days` |
| **Realized Lodging Revenue** | **`€25.99M`** | `€14.39M` | `€11.60M` |
| **Gross Revenue at Risk (Cancellations)** | **`€16.72M`** | `€10.88M` | `€5.84M` |
| **Gross Revenue Leakage %** | `39.15%` | `43.06%` | `33.49%` |
| **Repeated Guest Rate** | `3.15%` (`3,754`) | `2.50%` (`1,977`) | `4.44%` (`1,777`) |

---

## Dashboard Preview

### Power BI Workbook (`powerbi/Hotels_Demand_Analysis.png`)
![Power BI Dashboard Preview](powerbi/Hotels_Demand_Analysis.png)

> **QA Audit Transparency Note:** The screenshot above reflects the baseline [`powerbi/Hotel Booking Demand Analysis.pbix`](powerbi/Hotel%20Booking%20Demand%20Analysis.pbix) workbook prior to manual Power BI Desktop remediation. The SQA audit documented visual/measure defects in that baseline (e.g., *Cancellation Count* labeled as *Cancellation Rate*, total `PRT` bookings plotted instead of repeated guests, and non-chronological month sorting). Corrected DAX measures and step-by-step fix instructions are provided in [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax) and [`powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md`](powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md).

---

## Key Findings and Insights

### 1. Seasonality: Shoulder Months Drive City Volume; Summer Drives Resort ADR
![Normalized Seasonality and ADR](reports/figures/01_seasonality_demand_and_adr.png)
- Once uneven 2-year vs. 3-year monthly coverage is normalized, **City Hotel volume peaks in May (`4,111` bookings/mo), June (`3,943`/mo), and October (`3,797`/mo)**—not August (`2,989`/mo).
- **Resort Hotel** maintains steady Apr–Oct demand (`1,522–1,805`/mo) while **August ADR surges to `€184.62`** (`3.8×` November's `€48.13`).

### 2. Channel Economics: Direct Retains Revenue; Groups & Online TA Drive Leakage
![Channel Revenue and Cancellation Rate](reports/figures/02_market_segment_revenue_vs_risk.png)
- **`Online TA`** delivers the most realized revenue (**`€13.71M`**) alongside **`€10.23M` in gross canceled value** (`36.76%` cancellation rate).
- **`Groups`** loses more booked value (**`€2.80M`**) than it realizes (**`€1.87M`**) at a **`61.11%` cancellation rate**.
- **`Direct`** is the highest-retention major channel: **`15.37%` cancellation rate**, **`€115.63` ADR**, and **`€4.10M` realized revenue**.

### 3. Lead Time & Special Requests Strongly Separate Canceled vs. Committed Stays
![Lead Time and Special Requests Drivers](reports/figures/03_cancellation_drivers_lead_time_and_requests.png)
- **Lead Time:** Cancellation rates climb **5.9×** from **`9.60%` (`0–7d`)** to **`57.01%` (`181+d`)** (`Mann-Whitney U = 2.28B`, `p < 1e-300`, **rank-biserial `r = 0.3782`**). Bookings `91+` days ahead account for **`€9.91M`** (`59.2%`) of gross risk (**`€7.04M` uncollateralized**).
- **Engagement Signal:** Bookings with `0` special requests (`58.9%` of volume) cancel at **`47.77%`**, dropping to **`22.05%`** with `1` request and **`5.00%`** with `5` requests.

### 4. Source Markets, Confounding Control & Stay Patterns
![Top 10 Countries Performance](reports/figures/04_top_countries_performance.png)
![Stay Patterns Weekday vs Weekend](reports/figures/05_stay_patterns_weekday_vs_weekend.png)
- **Geographic Risk & Revenue Share (`Q12`):** Domestic `PRT` accounts for `40.7%` of bookings (`48,482`) and `85.3%` of repeated guests (`3,201`), yet contributes only **`21.32%` (`€5.54M`) of realized revenue** due to its **`56.73%` cancellation rate**. `GBR` (`12,119` bookings, `20.23%` cancel rate) contributes **`15.82%` (`€4.11M`)** on one-fourth the volume.
- **Confounding Verified (`Q11`):** Even within `No Deposit` bookings alone, `PRT` cancels far more than International guests across `Groups` (`56.95%` vs. `1.76%`) and `Offline TA/TO` (`44.88%` vs. `1.34%`).
- **Stay Duration:** Resort guests stay **45% longer** (`4.32` nights vs. `2.97` nights at City Hotel), led by Families (`4.75n`) and Group/Other (`4.92n`).

---

## Actionable Business Recommendations

1. **Gate `91+` Day Reservations with Tiered Deposits & Reconfirmation Checkpoints:** Apply refundable partial deposits or validated card holds for `91+d` bookings, paired with automated T-30 and T-14 reconfirmation prompts to recover uncommitted inventory ahead of `0–30d` demand.
2. **Shift Acquisition Toward Direct Bookings & Enforce `Groups` Attrition:** Promote direct-booking perks (breakfast, parking, flexible check-in) to repeat guests (`14.65%` cancel rate vs. `37.81%` new guests) and institute staged deposit/attrition clauses on `Groups` contracts.
3. **Audit `Non Refund` Accounting & Calibrate Domestic (`PRT`) Overbooking:** Reconcile `Non Refund` cancellations (`99.36%` canceled in PMS; `€3.60M` gross value, `97.18%` `PRT`) with Finance to verify actual cash forfeited vs. uncollected blocks, and calibrate domestic overbooking buffers separately from low-cancel international markets (`DEU 16.72%`, `FRA 18.58%`, `GBR 20.23%`).
4. **Automate `48-Hour` Post-Booking Preference Capture:** Prompt guests shortly after booking to register bedding, floor, parking, or arrival preferences to surface intent early.
5. **Align Dynamic Pricing to Property Seasonality:** Target City Hotel corporate/conference yield optimization in April–June and September–October; reserve Resort Hotel minimum-stay fences and peak ADR tiers for July–August.

---

## Business Impact and Value

*Observed revenue exposure is reported separately from illustrative scenario benchmarks (exact net ROI requires live A/B testing of conversion drop-off and OTA commission rates not present in the dataset):*

| Initiative | Verified Addressable Baseline | Illustrative Benchmark & Explicit Assumptions |
| :--- | :--- | :--- |
| **Long-Lead (`91+d`) Gates** | `51,100` bookings (`50.67%` cancel rate); **`€7.04M` uncollateralized** risk (`€9.91M` gross) | Protects high-risk uncollateralized inventory; *requires A/B test to verify deposit friction does not erode net bookings*. |
| **OTA-to-Direct Shift** | `Online TA`: `€23.93M` gross value, `36.76%` cancel rate vs. `Direct` `15.37%` cancel rate | Shifting **`10%` of `Online TA` gross volume (`€2.39M`)** to `Direct`'s cancellation rate corresponds to **`€511.9K` gross retained value over 26 months (`~€236K/yr`)**, *before OTA commission savings* (assumes `Direct` retention holds). |
| **Preference Capture (`48h`)** | `70,199` bookings with `0` special requests cancel at `47.77%` (`€11.52M` gross risk) | Improves pre-arrival engagement and ancillary upsell; *correlation does not imply full causal reduction without a controlled pilot*. |

---

## Repository Structure

```text
Hotel_Booking_Demand_Analysis/
├── .github/workflows/ci.yml                  # Automated CI pipeline + SQA test runner
├── data/
│   ├── raw/hotel_bookings.csv                # Preserved source dataset (119,390 rows)
│   └── processed/                            # Generated CSV, SQLite DB & audit JSON (gitignored)
├── docs/
│   └── DATA_DICTIONARY.md                    # 46-column schema & KPI definitions
├── notebooks/
│   └── 01_hotel_booking_eda.ipynb            # Reproducible, executed EDA notebook
├── powerbi/
│   ├── Hotel Booking Demand Analysis.pbix    # Baseline Power BI Desktop workbook
│   ├── Hotels_Demand_Analysis.png            # Baseline dashboard screenshot
│   ├── dax_measures.dax                      # Corrected DAX measures library
│   └── POWERBI_AUDIT_AND_FIX_GUIDE.md        # Visual QA audit & remediation guide
├── reports/
│   ├── figures/                              # 5 Python-generated analytical PNG charts
│   ├── BUSINESS_RECOMMENDATIONS.md           # Executive stakeholder brief
│   └── QA_AUDIT_REPORT.md                    # SQA audit & Python-to-SQL reconciliation
├── sql/
│   ├── 01_schema_and_validation.sql          # SQLite DDL, constraints, indexes & view
│   └── 02_business_analysis_queries.sql      # 12 analytical queries (CTEs & window functions)
├── src/
│   ├── __init__.py
│   ├── data_cleaning.py                      # Cleaning & feature engineering module
│   ├── build_database.py                     # SQLite loader & SQL query validator
│   ├── eda_visualizations.py                 # Analytical figure generator
│   └── run_pipeline.py                       # End-to-end pipeline entrypoint
├── tests/
│   └── test_data_pipeline.py                 # 7 automated SQA unit & reconciliation tests
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

---

## Installation and Execution Instructions

```bash
# 1. Clone the repository
git clone https://github.com/SatyaxLac/Hotel_Booking_Demand.git
cd Hotel_Booking_Demand

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Run the end-to-end pipeline (cleaning -> SQLite DB + 12 SQL queries -> 5 PNG figures)
python -m src.run_pipeline

# 4. Run the automated SQA verification suite (7 tests)
python -m unittest discover -s tests -v
```

---

## Limitations

- **No Room Inventory or Cost Data:** Total available room capacity, operating costs, and OTA commission percentages are absent from the PMS extract, so **Occupancy %**, **RevPAR**, and **Net Profit** cannot be calculated.
- **26-Month Uneven Window:** Coverage spans July 2015–August 2017 (`2` observations for Jan–Jun/Sep–Dec vs. `3` for Jul–Aug), requiring normalized monthly comparisons.
- **Missing `booking_id`:** Multi-room block reservations appear as exact duplicate rows (`31,980` rows flagged via `is_exact_duplicate_row`).
- **`Non Refund` Deposit Ambiguity:** `€3.60M` of canceled gross value carries `Non Refund` terms; PMS records do not show how much cash was collected versus defaulted.
- **Timing Bias & Leakage:** `assigned_room_type` reflects check-in operations (reverse causality), and `reservation_status` / `reservation_status_date` leak the target variable.

---

## Future Improvements

1. **Refresh Power BI Dashboard:** Apply [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax) in Power BI Desktop per [`powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md`](powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md) and update `powerbi/Hotels_Demand_Analysis.png`.
2. **Leakage-Free Predictive Scoring:** Train a calibrated cancellation risk model (excluding `reservation_status` and `reservation_status_date`) to score incoming arrival cohorts.
3. **Controlled Deposit & Reconfirmation Pilots:** Enrich future extracts with room capacity and OTA commission rates, and A/B test `91+d` reconfirmation/deposit policies.

---

## Author Information

- **GitHub:** [SatyaxLac](https://github.com/SatyaxLac)
- **Repository:** [Hotel_Booking_Demand](https://github.com/SatyaxLac/Hotel_Booking_Demand)
- **Email:** satyapr532@gmail.com
- **License:** [MIT](LICENSE) (code & documentation); dataset © original authors, CC BY 4.0
