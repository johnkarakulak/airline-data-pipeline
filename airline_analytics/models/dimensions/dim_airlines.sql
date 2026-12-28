SELECT DISTINCT
    airline AS airline_code

FROM {{ ref('stg_flights') }}