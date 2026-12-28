{{ config(materialized='view') }}

SELECT
    flight_date,
    year,
    month,
    day_of_week,

    airline,
    flight_number,
    tail_number,

    origin,
    origin_city,
    origin_state,

    destination,
    destination_city,
    destination_state,

    scheduled_departure,
    actual_departure,
    departure_delay,

    scheduled_arrival,
    actual_arrival,
    arrival_delay,

    cancelled,
    cancellation_code,
    diverted,

    distance,
    air_time,
    taxi_in,
    taxi_out,

    carrier_delay,
    weather_delay,
    nas_delay,
    security_delay,
    late_aircraft_delay,

    flight_status,
    route,
    data_quality_flag,

    CASE
        WHEN flight_status = 'Completed'
            AND arrival_delay >= 15 THEN 1

        WHEN flight_status = 'Completed'
            AND arrival_delay < 15 THEN 0

        ELSE NULL
    END AS is_delayed,

    CASE
        WHEN day_of_week IN (6, 7) THEN TRUE
        ELSE FALSE
    END AS is_weekend,

    EXTRACT(QUARTER FROM flight_date)::INTEGER AS quarter,

    loaded_at

FROM {{ source('staging', 'flights') }}