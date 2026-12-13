-- ============================================================================
-- 01_schema_and_validation.sql
-- Purpose: Define normalized analytical table schema, indexes, and QA checks
-- Engine:  SQLite 3 (ANSI-compatible SQL syntax)
-- ============================================================================

DROP TABLE IF EXISTS bookings;

CREATE TABLE bookings (
    booking_id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    hotel                           TEXT    NOT NULL CHECK (hotel IN ('City Hotel', 'Resort Hotel')),
    is_canceled                     INTEGER NOT NULL CHECK (is_canceled IN (0, 1)),
    lead_time                       INTEGER NOT NULL CHECK (lead_time >= 0),
    arrival_date_year               INTEGER NOT NULL,
    arrival_date_month              TEXT    NOT NULL,
    arrival_month_num               INTEGER NOT NULL CHECK (arrival_month_num BETWEEN 1 AND 12),
    arrival_date_week_number        INTEGER NOT NULL,
    arrival_date_day_of_month       INTEGER NOT NULL,
    arrival_date                    TEXT    NOT NULL,
    arrival_year_month              TEXT    NOT NULL,
    stays_in_weekend_nights         INTEGER NOT NULL CHECK (stays_in_weekend_nights >= 0),
    stays_in_week_nights            INTEGER NOT NULL CHECK (stays_in_week_nights >= 0),
    total_nights                    INTEGER NOT NULL CHECK (total_nights >= 0),
    adults                          INTEGER NOT NULL CHECK (adults >= 0),
    children                        INTEGER NOT NULL CHECK (children >= 0),
    babies                          INTEGER NOT NULL CHECK (babies >= 0),
    total_guests                    INTEGER NOT NULL CHECK (total_guests > 0),
    guest_segment                   TEXT    NOT NULL,
    meal                            TEXT    NOT NULL,
    country                         TEXT    NOT NULL,
    market_segment                  TEXT    NOT NULL,
    distribution_channel            TEXT    NOT NULL,
    is_repeated_guest               INTEGER NOT NULL CHECK (is_repeated_guest IN (0, 1)),
    previous_cancellations          INTEGER NOT NULL CHECK (previous_cancellations >= 0),
    previous_bookings_not_canceled  INTEGER NOT NULL CHECK (previous_bookings_not_canceled >= 0),
    reserved_room_type              TEXT    NOT NULL,
    assigned_room_type              TEXT    NOT NULL,
    has_room_type_change            INTEGER NOT NULL CHECK (has_room_type_change IN (0, 1)),
    booking_changes                 INTEGER NOT NULL CHECK (booking_changes >= 0),
    deposit_type                    TEXT    NOT NULL,
    agent                           INTEGER NOT NULL,
    company                         INTEGER NOT NULL,
    days_in_waiting_list            INTEGER NOT NULL CHECK (days_in_waiting_list >= 0),
    customer_type                   TEXT    NOT NULL,
    adr                             REAL    NOT NULL CHECK (adr >= 0 AND adr <= 1000),
    required_car_parking_spaces     INTEGER NOT NULL CHECK (required_car_parking_spaces >= 0),
    total_of_special_requests       INTEGER NOT NULL CHECK (total_of_special_requests >= 0),
    reservation_status              TEXT    NOT NULL,
    reservation_status_date         TEXT    NOT NULL,
    lead_time_bucket                TEXT    NOT NULL,
    estimated_revenue               REAL    NOT NULL,
    realized_revenue                REAL    NOT NULL,
    revenue_lost_to_cancellation    REAL    NOT NULL,
    is_exact_duplicate_row          INTEGER NOT NULL CHECK (is_exact_duplicate_row IN (0, 1)),
    is_zero_night_stay              INTEGER NOT NULL CHECK (is_zero_night_stay IN (0, 1))
);

-- Indexes for analytical slicing
CREATE INDEX idx_bookings_hotel_month     ON bookings (hotel, arrival_year_month);
CREATE INDEX idx_bookings_market_segment  ON bookings (market_segment, is_canceled);
CREATE INDEX idx_bookings_country         ON bookings (country, is_repeated_guest);
CREATE INDEX idx_bookings_lead_bucket     ON bookings (lead_time_bucket, is_canceled);

-- Analytical summary view (handles uneven year-month coverage cleanly)
DROP VIEW IF EXISTS v_monthly_hotel_performance;
CREATE VIEW v_monthly_hotel_performance AS
SELECT
    hotel,
    arrival_year_month,
    arrival_date_year,
    arrival_month_num,
    arrival_date_month,
    COUNT(*) AS total_bookings,
    SUM(is_canceled) AS canceled_bookings,
    SUM(CASE WHEN is_canceled = 0 THEN 1 ELSE 0 END) AS completed_bookings,
    ROUND(100.0 * AVG(is_canceled), 2) AS cancellation_rate_pct,
    ROUND(AVG(adr), 2) AS avg_adr_eur,
    ROUND(SUM(realized_revenue), 2) AS realized_revenue_eur,
    ROUND(SUM(revenue_lost_to_cancellation), 2) AS lost_revenue_eur
FROM bookings
GROUP BY hotel, arrival_year_month, arrival_date_year, arrival_month_num, arrival_date_month;
