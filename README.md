# Hotel Booking Demand Analysis

![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQL-SQLite3-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Power BI](https://img.shields.io/badge/BI-Power%20BI-F2C811?style=flat-square&logo=powerbi&logoColor=black)
[![CI](https://github.com/SatyaxLac/Hotel_Booking_Demand/actions/workflows/ci.yml/badge.svg)](https://github.com/SatyaxLac/Hotel_Booking_Demand/actions/workflows/ci.yml)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

End-to-end Business Analytics project examining **119,390 hotel booking records** across two Portuguese properties (**City Hotel** in Lisbon and **Resort Hotel** in the Algarve, July 2015 – August 2017) using **Python**, **SQL (SQLite)**, **scikit-learn**, and **Power BI**.

---

## Results at a Glance

| Metric | Portfolio Result | Key Business Takeaway |
| :--- | :---: | :--- |
| **Cancellation Rate** | **`37.08%`** (`44,198 / 119,208`) | `41.79%` City Hotel vs. `27.77%` Resort Hotel |
| **Revenue Realized vs. At Risk** | **`€25.99M`** realized / **`€16.72M`** gross risk | `€13.12M` is uncollateralized (`No Deposit`/`Refundable`); `€3.60M` carries `Non Refund` terms |
| **Biggest Risk Levers** | **`5.9×`** lead-time gap · **`61.1%`** Groups cancel | `91+d` bookings drive `59.2%` (`€9.91M`) of gross risk; `Direct` cancels at only `15.37%` |
| **Baseline Risk Model (2017 Test)** | **`0.83` ROC AUC** · **`2.58×`** top-decile lift | Leakage-free logistic regression trained on 2015–16 arrivals flags the riskiest 10% (`99.9%` cancel rate) |

![Executive Dashboard](reports/figures/00_executive_dashboard.png)

*Executive dashboard generated reproducibly from cleaned data (`src/dashboard.py`), correcting metric defects found in the legacy Power BI workbook (see [Power BI Audit & Remediation](#power-bi-audit-and-remediation)).*

---

## Business Problem & Objectives

Hospitality operators sell perishable room-nights: when `37.08%` of bookings cancel, properties face unsold inventory, distorted demand forecasts, and OTA commission pressure (`Online TA` = `47.32%` of volume).

**Objectives:**
1. Build a tested, reproducible Python + SQL pipeline (`119,390 -> 119,208` valid bookings, `0` nulls, `12` SQL queries).
2. Quantify realized revenue vs. gross revenue at risk, separating uncollateralized losses from `Non Refund` terms.
3. Correct uneven multi-year coverage (`2015–2017`) and isolate confounding factors (domestic `PRT` vs. deposit policy).
4. Deliver a leakage-free cancellation risk model and prioritized revenue/operations recommendations.

---

## Key Findings and Insights

### 1. Seasonality: Shoulder Months Drive City Volume; August Drives Resort ADR
![Normalized Seasonality and ADR](reports/figures/01_seasonality_demand_and_adr.png)
- Because July and August appear in `3` years (`2015–2017`) while all other months appear in `2`, raw totals inflate summer volume. After normalizing by observed years, **City Hotel peaks in May (`4,111` bookings/mo) and October (`3,797`/mo)**—not August (`2,989`/mo).
- **Resort Hotel** maintains steady Apr–Oct volume (`1,522–1,805`/mo) while **August ADR surges to `€184.62`** (`3.8×` November's `€48.13`).

### 2. Channel Economics: Direct Retains Revenue; Groups & Online TA Drive Leakage
![Channel Revenue and Cancellation Rate](reports/figures/02_market_segment_revenue_vs_risk.png)
- **`Online TA`** generates the most realized revenue (**`€13.71M`**) alongside **`€10.23M` in gross canceled value** (`36.76%` cancel rate).
- **`Groups`** loses more booked value (**`€2.80M`**) than it realizes (**`€1.87M`**) at a **`61.11%`** cancellation rate.
- **`Direct`** is the highest-retention major channel: **`15.37%` cancel rate**, **`€115.63` ADR**, and **`€4.10M` realized revenue**.

### 3. Lead Time Horizon & Guest Engagement
![Lead Time and Special Requests Drivers](reports/figures/03_cancellation_drivers_lead_time_and_requests.png)
- **Lead Time:** Cancellation rates rise **5.9×** from **`9.60%` (`0–7d`)** to **`57.01%` (`181+d`)** (`Mann-Whitney U = 2.28B`, `p < 1e-300`, **rank-biserial `r = 0.3782`**; Hotel × Cancellation Cramér's `V = 0.1370`).
- **Engagement:** Bookings with `0` special requests (`58.9%` of volume) cancel at **`47.77%`**, dropping to **`22.05%`** with `1` request and **`5.00%`** with `5` requests.

### 4. Source Markets, Confounding Control & Stay Patterns
![Top 10 Countries Performance](reports/figures/04_top_countries_performance.png)
![Stay Patterns Weekday vs Weekend](reports/figures/05_stay_patterns_weekday_vs_weekend.png)
- **Geographic Risk (`Q12`):** Domestic `PRT` accounts for `40.7%` of bookings (`48,482`) and `85.3%` of repeated guests (`3,201`), yet contributes only **`21.32%` (`€5.54M`)** of realized revenue due to its **`56.73%` cancel rate**. `GBR` (`20.23%` cancel rate) contributes **`15.82%` (`€4.11M`)** on one-fourth the volume.
- **Confounding Verified (`Q11`):** Restricting exclusively to `No Deposit` bookings confirms `PRT` still cancels far more than International guests across `Groups` (`56.95%` vs. `1.76%`) and `Offline TA/TO` (`44.88%` vs. `1.34%`).
- **Stay Duration:** Resort guests stay **45% longer** (`4.32n` vs. `2.97n` at City Hotel), led by Families (`4.75n`) and Group/Other (`4.92n`).

---

## Baseline Cancellation Risk Model (Leakage-Free)

To answer *"Can we score incoming reservations for cancellation risk?"*, [`src/cancellation_model.py`](src/cancellation_model.py) trains a logistic regression on **2015–2016 arrivals (`78,589` rows)** and evaluates out-of-time on **2017 arrivals (`40,619` rows)**, strictly excluding post-booking leakage columns (`reservation_status`, `reservation_status_date`, `assigned_room_type`, `has_room_type_change`, `required_car_parking_spaces`, `booking_changes`).

![Top Cancellation Risk Drivers](reports/figures/06_cancellation_model_drivers.png)

- **2017 Holdout Performance:** **ROC AUC `0.8319`** | **Average Precision `0.7922`** | **Top-Decile Lift `2.58×`** (`99.88%` actual cancellation rate among the highest-risk 10% vs. `38.74%` 2017 baseline).
- **Strongest Risk Drivers (Odds Ratios):** `Non Refund` deposit terms, prior cancellations, `Online TA` channel, and domestic `PRT` origin increase odds; special requests, prior completed stays, and `Corporate` bookings reduce odds.

---

## Actionable Recommendations & Addressable Impact

*Observed baseline exposure is separated from illustrative scenario benchmarks (net ROI requires A/B testing of conversion elasticity and OTA commission schedules not present in the dataset):*

| Priority | Action | Verified Addressable Pool | Illustrative Benchmark & Assumptions |
| :---: | :--- | :--- | :--- |
| **1** | **Tiered deposits & T-30/T-14 reconfirmation gates for `91+d` bookings** | `51,100` bookings (`50.67%` cancel rate); **`€7.04M` uncollateralized** risk (`€9.91M` gross) | Releases speculative rooms earlier for `0–30d` demand; *A/B test required to measure conversion drop-off*. |
| **2** | **Shift OTA share toward Direct & tighten `Groups` attrition** | `Online TA`: `€23.93M` gross value, `36.76%` cancel rate vs. `Direct` `15.37%` | Shifting `10%` of `Online TA` gross volume (`€2.39M`) to `Direct` retention corresponds to **`€511.9K` gross retained value over 26 months (`~€236K/yr`)**, *excluding OTA commission savings*. |
| **3** | **Audit `Non Refund` PMS accounting & calibrate `PRT` overbooking** | `Non Refund`: `99.36%` canceled (`€3.60M`, `97.18%` `PRT`); `Groups`: `61.11%` canceled | Reconciles forfeited cash vs. uncollected agency blocks; calibrates domestic buffers without raising walk risk for `DEU`/`FRA`/`GBR`. |
| **4** | **Automate `48h` post-booking preference capture** | `70,199` bookings with `0` special requests cancel at `47.77%` (`€11.52M` gross risk) | Encourages early guest engagement; *observational correlation requires pilot testing*. |

Full stakeholder brief: [`reports/BUSINESS_RECOMMENDATIONS.md`](reports/BUSINESS_RECOMMENDATIONS.md).

---

## KPI Summary (`N = 119,208` Validated Bookings)

| KPI | Portfolio | City Hotel | Resort Hotel |
| :--- | :---: | :---: | :---: |
| **Validated Bookings** | `119,208` | `79,162` | `40,046` |
| **Completed Stays (`Check-Out`)** | `75,010` | `46,084` | `28,926` |
| **Canceled Bookings (`Canceled` + `No-Show`)** | `44,198` | `33,078` | `11,120` |
| **Cancellation Rate** | `37.08%` | `41.79%` | `27.77%` |
| **Average Daily Rate (All / Realized)** | `€101.93` / `€100.17` | `€105.44` / `€106.04` | `€94.99` / `€90.83` |
| **Average Stay (Week / Weekend)** | `3.43n` | `2.97n` (`2.18` / `0.79`) | `4.32n` (`3.13` / `1.19`) |
| **Realized Revenue / Gross Risk** | `€25.99M` / `€16.72M` | `€14.39M` / `€10.88M` | `€11.60M` / `€5.84M` |
| **Gross Revenue Leakage %** | `39.15%` | `43.06%` | `33.49%` |
| **Repeated Guest Rate** | `3.15%` (`3,754`) | `2.50%` (`1,977`) | `4.44%` (`1,777`) |

---

## Methodology, Data Governance & Limitations

- **Source & License:** *Hotel Booking Demand Datasets* — Nuno António, Ana de Almeida, and Luís Nunes (2019), *Data in Brief*, Vol. 22, pp. 41–49 ([DOI: 10.1016/j.dib.2018.11.126](https://doi.org/10.1016/j.dib.2018.11.126), [PMC6297060](https://europepmc.org/article/PMC/PMC6297060)). Confirmed open access under **CC BY** via Europe PMC; all guest/hotel PII was scrubbed by the original authors. The MIT [`LICENSE`](LICENSE) applies to this repository's code and documentation only.
- **Cleaning & Audit Trail:** [`src/data_cleaning.py`](src/data_cleaning.py) removes `182` invalid rows (`180` zero-guest, `1` `adr = -6.38`, `1` `adr = 5400.0`), imputes nulls to `0` missing, and flags `31,980` multi-room block duplicates (`is_exact_duplicate_row`) instead of deleting them. Every analytical choice is documented in [`docs/DECISION_LOG.md`](docs/DECISION_LOG.md), [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md), and [`reports/QA_AUDIT_REPORT.md`](reports/QA_AUDIT_REPORT.md).
- **Limitations:** Total room capacity, operating costs, and OTA commission percentages are absent from the PMS extract (precluding Occupancy %, RevPAR, and Net Profit); `€3.60M` of canceled value carries `Non Refund` terms with unrecorded cash-forfeiture status.

---

## Power BI Audit and Remediation

The original baseline workbook ([`powerbi/Hotel Booking Demand Analysis.pbix`](powerbi/Hotel%20Booking%20Demand%20Analysis.pbix)) and its legacy screenshot ([`powerbi/Hotels_Demand_Analysis.png`](powerbi/Hotels_Demand_Analysis.png)) are preserved in `powerbi/`. During SQA review, visual and measure defects were identified in that baseline (counts labeled as rates, total `PRT` bookings plotted as repeated guests, non-chronological month sorting). Corrected DAX measures and step-by-step Power BI Desktop instructions are provided in [`powerbi/dax_measures.dax`](powerbi/dax_measures.dax) and [`powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md`](powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md).

---

## Repository Structure & Quickstart

```text
Hotel_Booking_Demand_Analysis/
├── .github/workflows/ci.yml              # GitHub Actions CI (pipeline + 8 SQA tests)
├── data/
│   ├── raw/hotel_bookings.csv            # Preserved source dataset (119,390 rows)
│   └── processed/                        # Generated CSV, SQLite DB & audit JSON (gitignored)
├── docs/
│   ├── DATA_DICTIONARY.md                # 46-column schema & KPI glossary
│   └── DECISION_LOG.md                   # Rationale for every cleaning & modeling choice
├── notebooks/
│   └── 01_hotel_booking_eda.ipynb        # Reproducible, executed EDA notebook
├── powerbi/
│   ├── Hotel Booking Demand Analysis.pbix
│   ├── Hotels_Demand_Analysis.png
│   ├── dax_measures.dax
│   └── POWERBI_AUDIT_AND_FIX_GUIDE.md
├── reports/
│   ├── figures/                          # Executive dashboard + 5 EDA charts + model chart
│   ├── model_metrics.json                # 2017 holdout evaluation metrics
│   ├── BUSINESS_RECOMMENDATIONS.md
│   └── QA_AUDIT_REPORT.md
├── sql/
│   ├── 01_schema_and_validation.sql
│   └── 02_business_analysis_queries.sql  # 12 analytical queries (CTEs & window functions)
├── src/
│   ├── data_cleaning.py
│   ├── build_database.py
│   ├── eda_visualizations.py
│   ├── dashboard.py
│   ├── cancellation_model.py
│   └── run_pipeline.py
├── tests/
│   └── test_data_pipeline.py             # 8 automated SQA & model tests
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

```bash
git clone https://github.com/SatyaxLac/Hotel_Booking_Demand.git
cd Hotel_Booking_Demand
pip install -r requirements.txt
python -m src.run_pipeline
python -m unittest discover -s tests -v
```

---

## Author

- **GitHub:** [SatyaxLac](https://github.com/SatyaxLac)
- **Repository:** [Hotel_Booking_Demand](https://github.com/SatyaxLac/Hotel_Booking_Demand)
- **License:** [MIT](LICENSE) (code & documentation); dataset © António, de Almeida & Nunes (2019), CC BY
