SELECT
    flight_date,
    airline AS airline_code,
    flight_number,
    tail_number,

    origin AS origin_airport_code,
    destination AS destination_airport_code,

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
    is_delayed,
    data_quality_flag,
    loaded_at

FROM {{ ref('stg_flights') }}