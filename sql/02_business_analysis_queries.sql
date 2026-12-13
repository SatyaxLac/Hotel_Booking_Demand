-- ============================================================================
-- 02_business_analysis_queries.sql
-- Purpose: Executive & operational SQL analytics answering key business questions
-- ============================================================================

-- Q1: Executive KPI Summary by Hotel Property
-- Business Question: How do City Hotel and Resort Hotel compare in volume,
-- cancellation rate, ADR, length of stay, and realized vs. lost revenue?
SELECT
    hotel,
    COUNT(*) AS total_bookings,
    SUM(CASE WHEN is_canceled = 0 THEN 1 ELSE 0 END) AS completed_bookings,
    SUM(is_canceled) AS canceled_bookings,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(AVG(adr), 2) AS avg_adr_eur,
    ROUND(AVG(CASE WHEN is_canceled = 0 THEN adr END), 2) AS realized_adr_eur,
    ROUND(AVG(lead_time), 1) AS avg_lead_time_days,
    ROUND(AVG(total_nights), 2) AS avg_stay_nights,
    ROUND(SUM(realized_revenue), 2) AS realized_revenue_eur,
    ROUND(SUM(revenue_lost_to_cancellation), 2) AS revenue_at_risk_eur
FROM bookings
GROUP BY hotel
ORDER BY total_bookings DESC;

-- Q2: Normalized Monthly Seasonality (Adjusting for Uneven Year Coverage)
-- Business Question: Which months genuinely drive peak demand and pricing?
-- Note: 2015 has Jul-Dec (6m), 2016 has Jan-Dec (12m), 2017 has Jan-Aug (8m),
-- so July & August appear in 3 years while other months appear in 2 years.
WITH monthly_ym AS (
    SELECT
        hotel,
        arrival_date_year,
        arrival_month_num,
        arrival_date_month,
        COUNT(*) AS month_bookings,
        SUM(is_canceled) AS month_canceled,
        AVG(adr) AS month_avg_adr,
        SUM(realized_revenue) AS month_realized_rev
    FROM bookings
    GROUP BY hotel, arrival_date_year, arrival_month_num, arrival_date_month
)
SELECT
    hotel,
    arrival_month_num,
    arrival_date_month,
    COUNT(DISTINCT arrival_date_year) AS years_observed,
    ROUND(AVG(month_bookings), 1) AS avg_monthly_bookings,
    ROUND(AVG(month_canceled), 1) AS avg_monthly_cancellations,
    ROUND(100.0 * SUM(month_canceled) / SUM(month_bookings), 2) AS cancellation_rate_pct,
    ROUND(AVG(month_avg_adr), 2) AS avg_adr_eur,
    ROUND(AVG(month_realized_rev), 2) AS avg_monthly_realized_rev_eur
FROM monthly_ym
GROUP BY hotel, arrival_month_num, arrival_date_month
ORDER BY hotel, arrival_month_num;

-- Q3: Market Segment Performance & Cancellation Risk
-- Business Question: Which booking channels deliver profitable realized revenue
-- versus high cancellation leakage?
SELECT
    market_segment,
    COUNT(*) AS total_bookings,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM bookings), 2) AS booking_share_pct,
    SUM(is_canceled) AS canceled_bookings,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(AVG(adr), 2) AS avg_adr_eur,
    ROUND(SUM(realized_revenue), 2) AS realized_revenue_eur,
    ROUND(SUM(revenue_lost_to_cancellation), 2) AS lost_revenue_eur,
    ROUND(
        100.0 * SUM(revenue_lost_to_cancellation)
        / NULLIF(SUM(estimated_revenue), 0),
        2
    ) AS revenue_leakage_pct
FROM bookings
GROUP BY market_segment
ORDER BY total_bookings DESC;

-- Q4: Lead Time Horizon vs. Cancellation Risk
-- Business Question: How strongly does booking lead time drive cancellations?
SELECT
    lead_time_bucket,
    COUNT(*) AS total_bookings,
    SUM(is_canceled) AS canceled_bookings,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(AVG(adr), 2) AS avg_adr_eur,
    ROUND(SUM(revenue_lost_to_cancellation), 2) AS lost_revenue_eur
FROM bookings
GROUP BY lead_time_bucket
ORDER BY CASE lead_time_bucket
    WHEN '0-7d' THEN 1
    WHEN '8-30d' THEN 2
    WHEN '31-90d' THEN 3
    WHEN '91-180d' THEN 4
    ELSE 5
END;

-- Q5: Deposit Policy Impact & the Non-Refundable Paradox
-- Business Question: How do deposit policies correlate with cancellations?
SELECT
    deposit_type,
    hotel,
    COUNT(*) AS total_bookings,
    SUM(is_canceled) AS canceled_bookings,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(AVG(lead_time), 1) AS avg_lead_time_days
FROM bookings
GROUP BY deposit_type, hotel
ORDER BY deposit_type, hotel;

-- Q6: Top 10 Source Countries (Total Bookings, Repeated Guests & Realized Revenue)
-- Business Question: Which source markets drive volume, loyalty, and realized value?
SELECT
    country,
    COUNT(*) AS total_bookings,
    SUM(is_repeated_guest) AS repeated_guests,
    ROUND(100.0 * AVG(is_repeated_guest), 2) AS repeat_guest_rate_pct,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(SUM(realized_revenue), 2) AS realized_revenue_eur
FROM bookings
GROUP BY country
ORDER BY total_bookings DESC
LIMIT 10;

-- Q7: Weekday vs. Weekend Stay Behavior by Hotel & Guest Segment
-- Business Question: How do stay patterns differ between leisure and city segments?
SELECT
    hotel,
    guest_segment,
    COUNT(*) AS bookings,
    ROUND(AVG(stays_in_week_nights), 2) AS avg_week_nights,
    ROUND(AVG(stays_in_weekend_nights), 2) AS avg_weekend_nights,
    ROUND(AVG(total_nights), 2) AS avg_total_nights,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(AVG(adr), 2) AS avg_adr_eur
FROM bookings
GROUP BY hotel, guest_segment
ORDER BY hotel, bookings DESC;

-- Q8: Customer Engagement (Special Requests) & Loyalty Retention Signal
-- Business Question: Do special requests and prior loyalty reduce cancellations?
SELECT
    total_of_special_requests,
    COUNT(*) AS bookings,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(AVG(adr), 2) AS avg_adr_eur
FROM bookings
GROUP BY total_of_special_requests
ORDER BY total_of_special_requests;

-- Q9: Repeated vs. First-Time Guests Comparison
SELECT
    CASE WHEN is_repeated_guest = 1 THEN 'Repeated Guest' ELSE 'New Guest' END AS guest_loyalty,
    COUNT(*) AS bookings,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(AVG(lead_time), 1) AS avg_lead_time_days,
    ROUND(AVG(adr), 2) AS avg_adr_eur,
    ROUND(SUM(realized_revenue), 2) AS realized_revenue_eur
FROM bookings
GROUP BY is_repeated_guest;

-- Q10: Duplicate-Row Sensitivity Analysis (All Records vs. Deduplicated)
-- Business Question: How do exact duplicate rows (group/TA blocks) affect KPIs?
SELECT
    'All Cleaned Records' AS dataset_scope,
    COUNT(*) AS row_count,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(AVG(adr), 2) AS avg_adr_eur,
    ROUND(SUM(realized_revenue), 2) AS realized_revenue_eur
FROM bookings
UNION ALL
SELECT
    'Unique Rows Only (is_exact_duplicate_row = 0)' AS dataset_scope,
    COUNT(*) AS row_count,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(AVG(adr), 2) AS avg_adr_eur,
    ROUND(SUM(realized_revenue), 2) AS realized_revenue_eur
FROM bookings
WHERE is_exact_duplicate_row = 0;

-- Q11: Multivariate Confounding Check (Domestic PRT vs. International within No Deposit)
-- Business Question: Is Portugal's 56.7% cancellation rate merely driven by Non-Refundable blocks?
SELECT
    CASE WHEN country = 'PRT' THEN 'PRT (Domestic)' ELSE 'International' END AS origin_scope,
    market_segment,
    COUNT(*) AS bookings,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(SUM(revenue_lost_to_cancellation), 2) AS gross_revenue_at_risk_eur
FROM bookings
WHERE deposit_type = 'No Deposit'
  AND market_segment IN ('Online TA', 'Offline TA/TO', 'Groups', 'Direct', 'Corporate')
GROUP BY origin_scope, market_segment
ORDER BY market_segment, origin_scope;

-- Q12: Top Countries Ranked by Realized Revenue Share (Window Functions)
-- Business Question: What share of total portfolio realized revenue does each top market contribute?
WITH country_rev AS (
    SELECT
        country,
        COUNT(*) AS total_bookings,
        SUM(is_repeated_guest) AS repeated_guests,
        ROUND(SUM(realized_revenue), 2) AS realized_revenue_eur,
        ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct
    FROM bookings
    GROUP BY country
)
SELECT
    RANK() OVER (ORDER BY realized_revenue_eur DESC) AS revenue_rank,
    country,
    total_bookings,
    repeated_guests,
    cancellation_rate_pct,
    realized_revenue_eur,
    ROUND(
        100.0 * realized_revenue_eur / SUM(realized_revenue_eur) OVER (),
        2
    ) AS pct_of_portfolio_realized_rev
FROM country_rev
ORDER BY revenue_rank
LIMIT 10;
