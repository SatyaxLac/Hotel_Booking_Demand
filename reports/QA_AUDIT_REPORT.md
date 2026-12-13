# Senior QA & Analytical Audit Report

**Project:** Hotel Booking Demand Analysis  
**Audit Scope:** Raw dataset (`hotel_bookings.csv`), Python EDA notebook, SQL layer, Power BI dashboard (`.pbix` + PNG), and repository documentation.

---

## 1. Executive Audit Scorecard (Before vs. After)

| Area | Initial State (Pre-Audit) | Remediated State (Post-Audit) |
| :--- | :--- | :--- |
| **Reproducibility** | Hardcoded Colab path (`/content/hotel_bookings.csv`); fails locally | One-command relative-path pipeline (`python -m src.run_pipeline`) |
| **Data Cleaning** | Uncleaned (`180` zero-guest rows, `adr = -6.38`, `adr = 5400`, `4` null `children`, `488` null `country`) | Automated cleaning removes `182` invalid records (`119,208` valid), imputes nulls to `0` missing, engineers revenue & stay features |
| **SQL Analytics** | `README.md` claimed SQL was used, but **0 SQL files existed** | Full SQLite schema + indexes + view (`sql/01_schema_and_validation.sql`) and 12 validated business queries including CTEs & window functions (`sql/02_business_analysis_queries.sql`) |
| **Statistical & Domain Rigor** | Unformatted default plots, no hypothesis tests, no seasonality normalization | Chi-square (`Cramér's V = 0.137`) & Mann-Whitney U (`r = 0.378`) tests, year-normalized monthly seasonality, duplicate sensitivity analysis, multivariate confounding check, leakage flags |
| **Power BI Dashboard** | 5 critical/high visual & metric defects (counts labeled as rates, total bookings plotted as repeated guests, unsorted months) | Existing `.pbix` & PNG preserved with full visual-by-visual audit, corrected DAX (`powerbi/dax_measures.dax`), and step-by-step fix guide |
| **Automated QA Testing** | None | `7` automated unit & SQL reconciliation tests in `tests/test_data_pipeline.py` (all passing) |
| **Portfolio Documentation** | Generic bullets with zero numbers | Quantified KPIs, embedded verified figures, executive recommendations, data dictionary |

---

## 2. Data Quality & Reconciliation Audit

### 2.1 Cleaning Summary (`src/data_cleaning.py`)
- **Raw Records:** `119,390` rows x `32` columns
- **Removed Invalid Records (`182` total):**
  - `180` zero-guest records (`adults + children + babies == 0`)
  - `1` negative ADR record (`adr = -6.38`, Resort Hotel)
  - `1` extreme data-entry ADR outlier (`adr = 5400.0`, City Hotel, canceled Offline TA/TO)
- **Cleaned Records:** `119,208` rows (`0` missing values across all `46` columns)
- **Structural Null Imputation:**
  - `children` (`4` nulls) -> `0` (integer)
  - `country` (`488` nulls) -> `'Unknown'`
  - `agent` (`16,340` nulls) -> `0` (no travel agent)
  - `company` (`112,593` nulls) -> `0` (no corporate account)
  - `meal == 'Undefined'` (`1,169` rows) -> standardized to `'SC'` (Self-Catering) per PMS schema specification

### 2.2 Python-to-SQLite Reconciliation
Verified programmatically in `tests/test_data_pipeline.py`:
- **Row Count Parity:** Python `119,208` == SQLite `bookings` `119,208`
- **Realized Revenue Parity:** `€25,986,976.03` (Python) == `€25,986,976.03` (SQL)
- **Lost Revenue Parity:** `€16,721,837.12` (Python) == `€16,721,837.12` (SQL)
- **Accounting Identity:** `estimated_revenue == realized_revenue + revenue_lost_to_cancellation` holds within `1e-6` for every row.

---

## 3. Critical Methodological Findings (Preventing Analytical Pitfalls)

1. **Duplicate Rows Represent Multi-Room Block Bookings (`31,980` exact duplicate rows in cleaned data):**
   - Because the PMS extract lacks a `booking_id`, identical rooms booked in a `Groups` or `Offline TA/TO` block appear as exact duplicate rows.
   - Blindly calling `drop_duplicates()` reduces the dataset by `26.8%` (`119,208 -> 87,228`) and artificially lowers the cancellation rate from **`37.08%`** to **`27.52%`**.
   - **Resolution:** All operational volume & revenue KPIs retain block bookings, while `is_exact_duplicate_row` enables explicit sensitivity comparison (SQL Query `Q10`).

2. **Uneven Multi-Year Calendar Coverage Distorts Raw Monthly Totals:**
   - `2015`: July–December (`6` months) | `2016`: January–December (`12` months) | `2017`: January–August (`8` months).
   - **July and August appear in 3 years**, whereas all other months appear in **2 years**.
   - Raw monthly sums falsely make August look like City Hotel's #1 demand month. Normalizing by observed years reveals City Hotel actually peaks in **May (`4,110.5` bookings/mo)** and **October (`3,797.0`/mo)**.

3. **Reverse Causality / Operational Timing Bias on Room Assignment:**
   - Bookings where `reserved_room_type != assigned_room_type` have a `5.41%` cancellation rate vs. `41.56%` when unchanged.
   - This does **not** mean room upgrades prevent cancellations; room reassignments typically occur at front-desk check-in for guests who have already arrived.

4. **Deterministic Target Leakage Columns:**
   - `reservation_status` (`Check-Out`, `Canceled`, `No-Show`) and `reservation_status_date` match `is_canceled` 100% (`Check-Out` == `0`; `Canceled`/`No-Show` == `1`) and must be excluded from any predictive cancellation model.

5. **Gross vs. Uncollateralized Revenue at Risk & Capacity Scope:**
   - Of `€16,721,837.12` gross canceled booking value, `€13,122,900.09` is completely uncollateralized (`No Deposit`/`Refundable`), whereas `€3,598,937.03` carries `Non Refund` deposit terms where forfeited deposits may partially offset net losses.
   - Total room inventory capacity is absent from the PMS extract, preventing direct Occupancy % and RevPAR calculations.

6. **Multivariate Confounding Verification (`PRT` × `Deposit` × `Segment`):**
   - `97.18%` (`14,175 / 14,586`) of `Non Refund` records are domestic `PRT`. However, restricting exclusively to `No Deposit` bookings confirms `PRT` still cancels substantially more than International guests across `Groups` (`56.95%` vs. `1.76%`), `Offline TA/TO` (`44.88%` vs. `1.34%`), `Online TA` (`45.17%` vs. `34.41%`), and `Direct` (`20.45%` vs. `10.77%`).
