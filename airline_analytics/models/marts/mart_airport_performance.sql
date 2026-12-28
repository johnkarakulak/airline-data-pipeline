SELECT
    d.year,
    d.month,
    d.year_month,

    a.airport_code,
    a.city,
    a.state,

    COUNT(*) AS total_flights,

    SUM(f.cancelled) AS cancelled_flights,

    COUNT(f.departure_delay) AS measured_departures,

    COUNT(*) FILTER (
        WHERE f.departure_delay >= 15
    ) AS delayed_departures,

    ROUND(
        AVG(f.departure_delay)::NUMERIC, 2
    ) AS avg_departure_delay,

    ROUND(
        AVG(f.cancelled) * 100, 2
    ) AS cancellation_rate

FROM {{ ref('fct_flights') }} f

JOIN {{ ref('dim_airports') }} a
    ON f.origin_airport_code = a.airport_code

JOIN {{ ref('dim_date') }} d
    ON f.flight_date = d.flight_date

GROUP BY
    d.year,
    d.month,
    d.year_month,
    a.airport_code,
    a.city,
    a.state