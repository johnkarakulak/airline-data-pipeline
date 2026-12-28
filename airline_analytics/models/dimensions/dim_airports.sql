WITH airports AS (

    SELECT
        origin AS airport_code,
        origin_city AS city,
        origin_state AS state,
        flight_date

    FROM {{ ref('stg_flights') }}

    UNION ALL

    SELECT
        destination AS airport_code,
        destination_city AS city,
        destination_state AS state,
        flight_date

    FROM {{ ref('stg_flights') }}

)

SELECT DISTINCT ON (airport_code)
    airport_code,
    city,
    state

FROM airports

ORDER BY airport_code, flight_date DESC, city, state