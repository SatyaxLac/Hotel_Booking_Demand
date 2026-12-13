# Power BI Dashboard Audit & Remediation Guide

This document provides a Senior Business Analyst / QA audit of the existing Power BI report ([Hotel Booking Demand Analysis.pbix](Hotel%20Booking%20Demand%20Analysis.pbix) and [Hotels_Demand_Analysis.png](Hotels_Demand_Analysis.png)), along with exact steps and DAX measures to bring the `.pbix` report to 100% analytical accuracy.

---

## 1. Visual-by-Visual QA Findings (Current Dashboard)

| Visual / Element | Current Behavior Observed in `.pbix` / PNG | Severity | Root Cause & Impact | Required Fix |
| :--- | :--- | :--- | :--- | :--- |
| **"Cancellation Rate by Arrival Month"** (Bar Chart) | Plots `Cancellation Count` (`5.2K` in Aug, `4.7K` in Jul) | **Critical** | 1) Labeled *Rate* while displaying *Count*. 2) July & August have 3 years of data (`2015–2017`) vs. 2 years for other months, inflating summer bars. | Use `[Cancellation Rate %]` (`0.0%` format) or `[Avg Monthly Cancellations]`, and sort chronologically (`arrival_month_num` Jan–Dec). |
| **"Repetative Guests by Country"** (Column Chart) | Title misspelled (`Repetative`); displays `PRT 49K, GBR 12K, FRA 10K...` | **Critical** | Internally contradicts the KPI card above it (`Sum of repeated guest = 3810`). Chart plots total bookings (`48,590` for PRT) instead of actual repeated guests (`3,201` for PRT, `105` for GBR). | Fix title to **"Repeated Guests & Rate by Country"** and bind Y-axis to `[Repeated Guests]` (`SUM(is_repeated_guest)`) or `[Repeat Guest Rate %]`. |
| **"Cancellation Rate by market segment"** (Donut Chart) | Shows `Online TA 50.4%`, `Groups 29.4%`, `Offline TA/TO 20.2%` | **High** | Donut chart sums to 100% across filtered segments—meaning it displays *share of cancellations*, NOT each segment's cancellation rate (`Groups = 61.1%`, `Online TA = 36.8%`, `Direct = 15.4%`). | Replace donut with a **horizontal bar chart** using `[Cancellation Rate %]` across all segments with a portfolio average reference line (`37.1%`). |
| **"Stays in Weeknights vs Stays in Weekend Nights"** (Line Chart) | Months ordered `January, February, November, March, July...`; Y-axis `~15–25` | **High** | Sorted descending by measure value instead of chronological month order, and aggregation does not reflect average stay length (`2.30` weeknights, `0.93` weekend nights) or total room-nights. | Sort `arrival_date_month` by `arrival_month_num` (`1..12`) in Data View and plot `[Avg Weeknights]` vs. `[Avg Weekend Nights]`. |
| **"Room Demand Stability"** (Pie Chart) | Shows `74.52%` vs `25.48%` for Rooms `A` and `D` | **Medium** | Plots `SUM(previous_bookings_not_canceled)` filtered to 2 rooms, which has no clear business definition for "demand stability". | Replace with **Realized vs. Lost Revenue by Market Segment** or **Lead-Time Cancellation Risk (`0-7d` to `181+d`)**. |
| **KPI Cards** | Shows `44K` Cancellations, `3810` Repeated Guests, `299K` Weeknights | **Medium** | Missing executive revenue and rate KPIs (`Total Bookings`, `Cancellation Rate %`, `ADR`, `Realized Revenue`, `Revenue Lost`). | Replace/expand KPI strip with: `Total Bookings (119.2K)`, `Cancellation Rate (37.1%)`, `ADR (€101.93)`, `Realized Revenue (€25.99M)`, `Revenue Lost (€16.72M)`. |
| **Data Source** | Connected directly to uncleaned raw CSV | **High** | Leaves `180` zero-guest rows, `adr = -6.38`, `adr = 5400`, `4` null `children`, and `488` null `country` values in the model. | Re-point Power Query source to `data/processed/hotel_bookings_cleaned.csv`. |

---

## 2. Step-by-Step Remediation Checklist in Power BI Desktop

1. **Generate the Cleaned Dataset Locally**
   ```bash
   python -m src.data_cleaning
   ```
   This outputs `data/processed/hotel_bookings_cleaned.csv` (`119,208` validated rows with engineered revenue, lead-time bucket, and date columns).

2. **Repoint Data Source in Power Query**
   - Open `powerbi/Hotel Booking Demand Analysis.pbix` in Power BI Desktop.
   - Go to **Transform Data -> Data Source Settings -> Change Source** and point to `data/processed/hotel_bookings_cleaned.csv`.
   - Ensure `arrival_date` is typed as `Date`, `adr` and revenue columns as `Decimal Number`, and integer columns as `Whole Number`.

3. **Fix Chronological Month Sorting**
   - In **Data View**, select column `arrival_date_month`.
   - Click **Column tools -> Sort by column -> `arrival_month_num`**.
   - Repeat for `lead_time_bucket` if needed (or use a custom sort column `0-7d`, `8-30d`, `31-90d`, `91-180d`, `181+d`).

4. **Add Corrected DAX Measures**
   - Copy all measures from [`powerbi/dax_measures.dax`](dax_measures.dax) into a dedicated `_Measures` table (or the main table).
   - Format percentages as `0.0%`, ADR as `€#,##0.00`, and revenue as `€#,##0.00,,"M"` (or `€#,##0`).

5. **Update Visuals & Re-Export Screenshot**
   - Replace the 5 audited visuals using the measures specified in Section 1.
   - Export updated dashboard screenshot to `powerbi/Hotels_Demand_Analysis.png` and commit to GitHub.
