Skills and technologies used: Third-party API integration, caching strategy, environment variable management.

Weather API Wrapper Service
Let’s take our API magic to the next level with this new backend project. Now instead of just relying on a database, we’re going to tackle two new topics:

![alt text](image.png)

Using external services.

Adding caching through the use of a quick in-memory storage.

As for the actual weather API to use, you can use your favorite one, as a suggestion, here is a link to Visual Crossing’s API, it’s completely FREE and easy to use.

Regarding the in-memory cache, a pretty common recommendation is to use Redis, you can read more about it here, and as a recommendation, you could use the city code entered by the user as the key, and save there the result from calling the API.

At the same time, when you “set” the value in the cache, you can also give it an expiration time in seconds (using the EX flag on the SET command). That way the cache (the keys) will automatically clean itself when the data is old enough (for example, giving it a 12-hours expiration time).

## Backend FastAPI Service

This repo now contains a FastAPI backend that sits behind a single `/weather` endpoint. Requests are cached in Redis to avoid hitting the upstream API repeatedly, and the last response per city is persisted in Postgres for auditing or debugging.

### Project layout

- `backend/app` – FastAPI code, SQLAlchemy models, and Redis/cache helpers
- `backend/sql` – manual SQL migrations (no Alembic)
- `backend/requirements.txt` – Python dependencies for the backend service
- `docker-compose.yml` – Docker services for the API, Postgres, and Redis

### Environment variables

Copy `backend/.env.example` to `backend/.env` and set the values that fit your environment. The most important ones are:

- `DATABASE_URL` – e.g. `postgresql+psycopg2://weather_user:weather_pass@postgres:5432/weather_db`
- `REDIS_URL` – e.g. `redis://redis:6379/0`
- `WEATHER_API_KEY` – API key for your weather provider
- `CACHE_TTL_SECONDS` – cache expiration in seconds (default 12 hours)

### Manual migrations

Alembic is intentionally not used. Run the SQL files in `backend/sql` yourself before starting the app so tables exist:

```bash
psql postgresql://weather_user:weather_pass@localhost:5432/weather_db -f backend/sql/0001_create_weather_observations.sql
```

If you’re running everything via Docker Compose, the command becomes:

```bash
docker compose exec postgres psql -U weather_user -d weather_db -f /app/sql/0001_create_weather_observations.sql
```

(The compose file mounts the `sql` folder into the backend container. To run migrations inside Postgres you can `docker compose cp backend/sql/0001_create_weather_observations.sql postgres:/tmp/` and execute it from there.)

Track new schema changes by adding new numbered SQL files to `backend/sql` and applying them manually.

### Running locally with Docker Compose

```bash
docker compose up --build
```

The FastAPI docs will be available at [http://localhost:8000/docs](http://localhost:8000/docs).

### Hitting the API

```bash
curl "http://localhost:8000/weather?city=Boston&country_code=US"
```

The response will include `cache_hit` so you can confirm when Redis served the result.
