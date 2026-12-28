SELECT
    d.year,
    d.month,
    d.year_month,
    a.airline_code,

    COUNT(*) AS total_flights,

    SUM(f.cancelled) AS cancelled_flights,

    SUM(f.diverted) AS diverted_flights,

    COUNT(f.is_delayed) AS measured_arrivals,

    SUM(f.is_delayed) AS delayed_flights,

    ROUND(
        AVG(f.arrival_delay)::NUMERIC, 2
    ) AS avg_arrival_delay,

    ROUND(
        AVG(f.departure_delay)::NUMERIC, 2
    ) AS avg_departure_delay,

    ROUND(
        AVG(f.is_delayed) * 100, 2
    ) AS delay_rate,

    ROUND(
        AVG(f.cancelled) * 100, 2
    ) AS cancellation_rate

FROM {{ ref('fct_flights') }} f

JOIN {{ ref('dim_airlines') }} a
    ON f.airline_code = a.airline_code

JOIN {{ ref('dim_date') }} d
    ON f.flight_date = d.flight_date

GROUP BY
    d.year,
    d.month,
    d.year_month,
    a.airline_code