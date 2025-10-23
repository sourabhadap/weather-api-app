-- Manual migration: create table for storing weather observations.
CREATE TABLE IF NOT EXISTS weather_observations (
    id SERIAL PRIMARY KEY,
    city VARCHAR(128) NOT NULL,
    country_code VARCHAR(8),
    temperature_c DOUBLE PRECISION NOT NULL,
    conditions VARCHAR(256) NOT NULL,
    humidity DOUBLE PRECISION,
    wind_speed_kph DOUBLE PRECISION,
    fetched_at TIMESTAMP WITH TIME ZONE NOT NULL,
    raw_payload TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_weather_observations_city_country
    ON weather_observations (city, country_code);
