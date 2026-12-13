# Data Dictionary & KPI Glossary

**Source Dataset:** `data/raw/hotel_bookings.csv` (`119,390` raw rows x `32` columns)  
**Cleaned Dataset:** `data/processed/hotel_bookings_cleaned.csv` (`119,208` valid rows x `46` columns)  
**Source Attribution:** Antonio, Almeida & Nunes (2019), *Hotel booking demand datasets*, Data in Brief, 22, 41–49.

---

## 1. Raw Source Columns (`32` Columns)

| Column | Type | Cleaning Rule / Treatment | Business Definition |
| :--- | :--- | :--- | :--- |
| `hotel` | `TEXT` | Retained (`City Hotel`, `Resort Hotel`) | Property type (`City Hotel` in Lisbon; `Resort Hotel` in Algarve). |
| `is_canceled` | `INTEGER` | Retained (`0` / `1`) | Binary target: `1` if booking was canceled or no-show; `0` if checked out. |
| `lead_time` | `INTEGER` | Retained (`>= 0`) | Days elapsed between booking entry date and scheduled arrival date. |
| `arrival_date_year` | `INTEGER` | Retained (`2015–2017`) | Calendar year of arrival (`2015` Jul–Dec, `2016` Jan–Dec, `2017` Jan–Aug). |
| `arrival_date_month` | `TEXT` | Retained (`January–December`) | Calendar month name of scheduled arrival. |
| `arrival_date_week_number` | `INTEGER` | Retained (`1–53`) | ISO week number of arrival date. |
| `arrival_date_day_of_month` | `INTEGER` | Retained (`1–31`) | Day of month of scheduled arrival. |
| `stays_in_weekend_nights` | `INTEGER` | Retained (`>= 0`) | Number of weekend nights (Saturday or Sunday) booked. |
| `stays_in_week_nights` | `INTEGER` | Retained (`>= 0`) | Number of weeknights (Monday–Friday) booked. |
| `adults` | `INTEGER` | Filter `total_guests > 0` | Number of adults in party (`180` zero-guest rows removed). |
| `children` | `INTEGER` | `4` nulls imputed to `0`; cast to `int` | Number of children in party. |
| `babies` | `INTEGER` | Retained (`>= 0`) | Number of babies in party. |
| `meal` | `TEXT` | `'Undefined'` (`1,169`) -> `'SC'` | Meal plan: `BB` (Bed & Breakfast), `HB` (Half Board), `FB` (Full Board), `SC` (Self-Catering / none). |
| `country` | `TEXT` | `488` nulls imputed to `'Unknown'` | ISO 3166-1 alpha-3 country code of guest origin. |
| `market_segment` | `TEXT` | Retained | Channel segment (`Online TA`, `Offline TA/TO`, `Groups`, `Direct`, `Corporate`, `Complementary`, `Aviation`, `Undefined`). |
| `distribution_channel` | `TEXT` | Retained | Booking distribution channel (`TA/TO`, `Direct`, `Corporate`, `GDS`, `Undefined`). |
| `is_repeated_guest` | `INTEGER` | Retained (`0` / `1`) | `1` if guest had a prior profile in PMS; `0` otherwise. |
| `previous_cancellations` | `INTEGER` | Retained | Number of prior bookings canceled by guest before current booking. |
| `previous_bookings_not_canceled` | `INTEGER` | Retained | Number of prior non-canceled bookings by guest. |
| `reserved_room_type` | `TEXT` | Retained (`A–P`) | Anonymized code for room type reserved at booking time. |
| `assigned_room_type` | `TEXT` | Retained (`A–P`) | Anonymized code for room type assigned (often finalized at check-in). |
| `booking_changes` | `INTEGER` | Retained | Count of amendments made to booking prior to check-in or cancellation. |
| `deposit_type` | `TEXT` | Retained | `No Deposit`, `Non Refund`, or `Refundable`. |
| `agent` | `INTEGER` | `16,340` nulls -> `0`; cast to `int` | Anonymized ID of travel agency (`0` = no agency / direct). |
| `company` | `INTEGER` | `112,593` nulls -> `0`; cast to `int` | Anonymized ID of corporate account (`0` = no corporate account). |
| `days_in_waiting_list` | `INTEGER` | Retained | Days reservation stayed on waitlist before confirmation. |
| `customer_type` | `TEXT` | Retained | `Transient`, `Transient-Party`, `Contract`, or `Group`. |
| `adr` | `REAL` | Removed `adr < 0` (`1` row) & `adr > 1000` (`1` row) | Average Daily Rate in EUR (`lodging revenue / total nights`). |
| `required_car_parking_spaces` | `INTEGER` | Retained | Parking spaces requested by guest. |
| `total_of_special_requests` | `INTEGER` | Retained | Count of special requests (e.g., high floor, twin beds). |
| `reservation_status` | `TEXT` | Retained (**leakage warning**) | Final PMS status: `Check-Out`, `Canceled`, or `No-Show`. |
| `reservation_status_date` | `TEXT` | Retained (**leakage warning**) | ISO date (`YYYY-MM-DD`) when `reservation_status` was last set. |

---

## 2. Engineered Features & QA Flags (`14` Columns)

| Column | Type | Formula / Derivation | Analytical Purpose |
| :--- | :--- | :--- | :--- |
| `total_nights` | `INTEGER` | `stays_in_weekend_nights + stays_in_week_nights` | Total booked length of stay (`645` day-use/zero-night rows flagged). |
| `total_guests` | `INTEGER` | `adults + children + babies` | Total occupancy count (`> 0` enforced). |
| `guest_segment` | `TEXT` | `Family`, `Solo`, `Couple`, `Group/Other` | Operational party classification. |
| `arrival_month_num` | `INTEGER` | `1..12` mapped from `arrival_date_month` | Enables chronological Jan–Dec sorting in SQL and Power BI. |
| `arrival_date` | `TEXT` | `YYYY-MM-DD` constructed from year/month/day | Standard ISO arrival date. |
| `arrival_year_month` | `TEXT` | `YYYY-MM` | Year-month key for normalizing uneven 2-year vs. 3-year coverage. |
| `lead_time_bucket` | `TEXT` | `0-7d`, `8-30d`, `31-90d`, `91-180d`, `181+d` | Standard booking window stratification. |
| `estimated_revenue` | `REAL` | `ROUND(adr * total_nights, 2)` | Gross booked lodging value (EUR). |
| `realized_revenue` | `REAL` | `estimated_revenue` if `is_canceled == 0` else `0` | Lodging revenue from completed stays (`Check-Out`). |
| `revenue_lost_to_cancellation` | `REAL` | `estimated_revenue` if `is_canceled == 1` else `0` | Upper-bound gross revenue at risk (`Non Refund` deposits may partially offset). |
| `is_exact_duplicate_row` | `INTEGER` | `df.duplicated(keep='first')` (`0` / `1`) | Flags multi-room block duplicates (`31,980` rows) for sensitivity analysis. |
| `is_zero_night_stay` | `INTEGER` | `1` if `total_nights == 0` else `0` | Flags `645` zero-night stays (`0` have `adr > 0`). |
| `has_room_type_change` | `INTEGER` | `1` if `reserved_room_type != assigned_room_type` | Operational check-in reassignment flag (subject to reverse causality bias). |

---

## 3. Core Business KPI Definitions

- **Cancellation Rate (%):** `SUM(is_canceled) / COUNT(*) * 100`
- **Normalized Monthly Demand:** `AVG(monthly_bookings)` across observed years (`2` or `3` depending on calendar month) to remove July/August 3-year overcounting.
- **Gross Revenue Leakage (%):** `SUM(revenue_lost_to_cancellation) / SUM(estimated_revenue) * 100`
- **Repeat Guest Rate (%):** `SUM(is_repeated_guest) / COUNT(*) * 100`
- **Note on Occupancy & RevPAR:** Total room inventory capacity is not present in the source PMS extract, so Occupancy % and RevPAR cannot be derived directly.
