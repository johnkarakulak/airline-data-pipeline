CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;

CREATE TABLE IF NOT EXISTS staging.flights (

    flight_date DATE NOT NULL,
    year SMALLINT NOT NULL,
    month SMALLINT NOT NULL,
    day_of_week SMALLINT NOT NULL,

    airline VARCHAR(10) NOT NULL,
    flight_number VARCHAR(10) NOT NULL,
    tail_number VARCHAR(20),

    origin VARCHAR(3) NOT NULL,
    origin_city TEXT,
    origin_state VARCHAR(2),

    destination VARCHAR(3) NOT NULL,
    destination_city TEXT,
    destination_state VARCHAR(2),

    scheduled_departure INTEGER,
    actual_departure INTEGER,
    departure_delay DOUBLE PRECISION,

    scheduled_arrival INTEGER,
    actual_arrival INTEGER,
    arrival_delay DOUBLE PRECISION,

    cancelled SMALLINT NOT NULL,
    cancellation_code VARCHAR(5),
    diverted SMALLINT NOT NULL,

    distance DOUBLE PRECISION,
    air_time DOUBLE PRECISION,
    taxi_in DOUBLE PRECISION,
    taxi_out DOUBLE PRECISION,

    carrier_delay DOUBLE PRECISION,
    weather_delay DOUBLE PRECISION,
    nas_delay DOUBLE PRECISION,
    security_delay DOUBLE PRECISION,
    late_aircraft_delay DOUBLE PRECISION,

    flight_status VARCHAR(20),
    route VARCHAR(10),
    data_quality_flag BOOLEAN NOT NULL,

    loaded_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT valid_month CHECK (month BETWEEN 1 AND 12),
    CONSTRAINT valid_day CHECK (day_of_week BETWEEN 1 AND 7),
    CONSTRAINT valid_cancelled CHECK (cancelled IN (0, 1)),
    CONSTRAINT valid_diverted CHECK (diverted IN (0, 1))
);