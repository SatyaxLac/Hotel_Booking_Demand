# Executive Business Recommendations Brief

**Prepared for:** Revenue Management, Distribution, Front Office & Finance Leadership  
**Dataset Scope:** `119,208` Validated Bookings (City Hotel & Resort Hotel, `2015-07-01` to `2017-08-31`)

---

## 1. Portfolio Financial & Operational Baseline (Observed)
- **Total Validated Bookings:** `119,208` (`79,162` City Hotel | `40,046` Resort Hotel)
- **Overall Cancellation Rate:** `37.08%` (`41.79%` City Hotel | `27.77%` Resort Hotel)
- **Realized Lodging Revenue (Completed Stays):** `€25.99M` (`€14.39M` City | `€11.60M` Resort)
- **Gross Revenue at Risk (Cancellations):** `€16.72M` (`€13.12M` uncollateralized `No Deposit`/`Refundable` + `€3.60M` `Non Refund`, representing `39.15%` of gross booked revenue potential)
- **Average Daily Rate (ADR):** `€101.93` (`€105.44` City | `€94.99` Resort)
- **Repeated Guest Rate:** `3.15%` overall (`2.50%` City | `4.44%` Resort)

---

## 2. Prioritized Recommendations (Findings vs. Proposed Actions & Assumptions)

### Recommendation 1: Introduce Tiered Deposit & Reconfirmation Gates for `91+` Day Bookings
- **Observed Finding:** Cancellation rate rises monotonically across lead-time windows from **`9.60%` (`0–7d`)** to **`27.89%` (`8–30d`)**, **`37.73%` (`31–90d`)**, **`44.74%` (`91–180d`)**, and **`57.01%` (`181+d`)** (`Mann-Whitney U = 2.28B`, rank-biserial `r = 0.38`). Bookings over `90` days ahead total `51,100` reservations (`50.67%` cancellation rate) and represent **`€9.91M` (`59.2%`)** of gross revenue at risk, including **`€7.04M` in uncollateralized (`No Deposit`/`Refundable`) exposure**.
- **Proposed Action:** Require a refundable partial deposit or validated card hold for `91+d` bookings, paired with automated T-30 and T-14 reconfirmation prompts to release uncommitted rooms before peak booking windows (`0–30d`).
- **Expected Impact & Assumptions:** Protects a share of the `€7.04M` uncollateralized `91+d` exposure and improves early inventory re-sellability. *Assumption:* must be A/B tested to verify conversion drop-off does not exceed cancellation savings.

### Recommendation 2: Rebalance Channel Mix Toward `Direct` & Enforce `Groups` Attrition
- **Observed Finding:** `Direct` bookings cancel at **`15.37%`** with **`€115.63` ADR** (`€4.10M` realized vs. `€0.99M` lost). Conversely, `Online TA` carries **`€10.23M` gross lost revenue** (`36.76%` cancel rate on `€23.93M` gross value), and `Groups` loses more revenue (**`€2.80M`**) than it realizes (**`€1.87M`**) at a **`61.11%`** cancellation rate.
- **Proposed Action:** Offer direct-booking incentives (breakfast/parking perks, flexible check-in) targeting repeat guests (`14.65%` cancel rate vs. `37.81%` new guests), and tighten `Groups` contract attrition schedules and staged deposits.
- **Expected Impact & Assumptions:** *Illustrative scenario:* Shifting `10%` of `Online TA` gross booked volume (`€2.39M`) from `36.76%` cancellation to `Direct`'s `15.37%` rate corresponds to **`€511.9K` in gross retained lodging revenue over the 26-month observation window (~`€236K/year`)**, excluding unmeasured OTA commission savings. *Assumption:* assumes migrated guests exhibit `Direct`-like cancellation behavior.

### Recommendation 3: Audit `Non Refund` PMS Recording & Domestic `PRT` Overbooking Calibration
- **Observed Finding:** `Non Refund` reservations show a **`99.81%` cancellation rate at City Hotel** (`12,843 / 12,867`) and **`95.99%` at Resort Hotel** (`1,650 / 1,719`), totaling `€3.60M` in gross canceled value (`97.18%` from `PRT`). Crucially, controlling for deposit type (`No Deposit` only) confirms `PRT` still cancels substantially more than International guests (`Groups`: `56.95%` vs. `1.76%`; `Offline TA/TO`: `44.88%` vs. `1.34%`).
- **Proposed Action:** Audit PMS deposit collection/forfeiture accounting with Finance to determine how much `Non Refund` value was actually collected, and calibrate segment-specific overbooking buffers for domestic `PRT` channels.
- **Expected Impact & Assumptions:** Prevents phantom revenue forecasting and reduces spoilage on high-risk domestic allocations without increasing denied-boarding walk risk for low-cancel international segments (`DEU 16.72%`, `FRA 18.58%`, `GBR 20.23%`).

### Recommendation 4: Deploy Automated `48-Hour` Post-Booking Special Request Capture
- **Observed Finding:** Bookings with `0` special requests (`70,199` rows, `58.9%` of volume) cancel at **`47.77%`** (`€11.52M` gross risk), dropping to **`22.05%`** with `1` request and **`5.00%`** with `5` requests, while ADR rises from `€95.03` (`0` requests) to `€130.57` (`4` requests).
- **Proposed Action:** Send a self-service preference prompt 48 hours after reservation (bed type, floor, parking, arrival window).
- **Expected Impact & Assumptions:** *Caution:* special-request submission is observational and correlates with guest intent; a controlled pilot is needed to measure causal cancellation reduction.

### Recommendation 5: Align Dynamic Pricing & Staffing to Normalized Property Seasonality
- **Observed Finding:** Normalizing for uneven multi-year coverage (`2015–2017`), City Hotel peaks in **May (`4,111` bookings/mo)** and **October (`3,797`/mo)** rather than midsummer (`2,989`/mo in August), while Resort Hotel stays `45%` longer (`4.32n` vs. `2.97n`) and commands peak **August ADR of `€184.62`** (`3.8x` November's `€48.13`).
- **Proposed Action:** Focus City Hotel corporate/event yield optimization on April–June and September–October, and reserve Resort Hotel minimum-stay restrictions and peak rate fences for July–August.

---

## 3. Data Limitations & Next Steps
- **Scope Limitations:** Total room capacity, operating costs, and OTA commission rates are absent from the source PMS extract, precluding **Occupancy %**, **RevPAR**, and **Net Profit** calculations.
- **Next Steps:** Refresh the Power BI workbook using [`powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md`](../powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md), train a leakage-free cancellation propensity model (`reservation_status` excluded), and instrument A/B tests on `91+d` deposit/reconfirmation rules.
