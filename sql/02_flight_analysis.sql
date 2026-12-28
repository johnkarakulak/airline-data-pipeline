SELECT
    airline,
    COUNT(*) AS total_flights,
    ROUND(AVG(arrival_delay)::NUMERIC, 2)
        AS avg_arrival_delay,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE arrival_delay < 15
        ) / NULLIF(COUNT(arrival_delay), 0),
        2
    ) AS on_time_percentage
FROM staging.flights
WHERE flight_status = 'Completed'
GROUP BY airline
HAVING COUNT(*) >= 10000
ORDER BY on_time_percentage DESC;

SELECT
    origin,
    origin_city,
    COUNT(*) AS total_departures,
    ROUND(AVG(departure_delay)::NUMERIC, 2)
        AS avg_departure_delay,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE departure_delay >= 15
        ) / COUNT(*),
        2
    ) AS delayed_percentage
FROM staging.flights
WHERE departure_delay IS NOT NULL
GROUP BY origin, origin_city
HAVING COUNT(*) >= 50000
ORDER BY avg_departure_delay DESC
LIMIT 10;

WITH yearly_metrics AS (
    SELECT
        year,
        COUNT(*) AS total_flights,
        SUM(cancelled) AS cancellations,
        ROUND(
            100.0 * SUM(cancelled) / COUNT(*),
            2
        ) AS cancellation_rate
    FROM staging.flights
    WHERE month BETWEEN 1 AND 10
    GROUP BY year
)

SELECT
    year,
    total_flights,
    cancellations,
    cancellation_rate,
    ROUND(
        cancellation_rate -
        LAG(cancellation_rate) OVER (ORDER BY year),
        2
    ) AS change_percentage_points
FROM yearly_metrics
ORDER BY year;