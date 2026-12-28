SELECT DISTINCT
    flight_date,
    year,
    quarter,
    month,
    day_of_week,
    is_weekend,
    TO_CHAR(flight_date, 'FMMonth') AS month_name,
    TO_CHAR(flight_date, 'FMDay') AS day_name,
    TO_CHAR(flight_date, 'YYYY-MM') AS year_month

FROM {{ ref('stg_flights') }}