SELECT
    d.year,
    d.month,
    d.year_month,
    d.quarter,

    COUNT(*) AS total_flights,

    SUM(f.cancelled) AS cancelled_flights,

    SUM(f.diverted) AS diverted_flights,

    COUNT(f.is_delayed) AS measured_arrivals,

    SUM(f.is_delayed) AS delayed_flights,

    ROUND(
        AVG(f.arrival_delay)::NUMERIC, 2
    ) AS avg_arrival_delay,

    SUM(f.carrier_delay) AS carrier_delay_minutes,

    SUM(f.weather_delay) AS weather_delay_minutes,

    SUM(f.nas_delay) AS nas_delay_minutes,

    SUM(f.security_delay) AS security_delay_minutes,

    SUM(f.late_aircraft_delay) AS late_aircraft_delay_minutes,

    ROUND(
        AVG(f.cancelled) * 100, 2
    ) AS cancellation_rate

FROM {{ ref('fct_flights') }} f

JOIN {{ ref('dim_date') }} d
    ON f.flight_date = d.flight_date

GROUP BY
    d.year,
    d.month,
    d.year_month,
    d.quarter