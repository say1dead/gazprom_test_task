# Load Test Results

## Scenario

The load profile is described in `locustfile.py`:

- 80% requests: `POST /devices/{device_id}/measurements`;
- 20% requests: `GET /devices/{device_id}/analytics`;
- each virtual user creates a unique device on start.

## Environment

- Docker Compose services: API, PostgreSQL, Redis, Celery worker.
- Locust command was executed inside the API container.
- Command:

```bash
docker compose exec -T api locust -f locustfile.py --host http://localhost:8000 --headless -u 20 -r 5 -t 30s
```

## Result

```text
Users: 20
Spawn rate: 5 users/s
Duration: 30 seconds
Total requests: 4231
Failures: 0 (0.00%)
Aggregated throughput: 142.87 req/s
Aggregated response time:
  min: 2 ms
  avg: 8 ms
  median: 7 ms
  max: 50 ms
```

Endpoint details:

```text
POST /devices
  requests: 20
  failures: 0
  avg: 27 ms
  median: 27 ms
  max: 39 ms

POST /devices/{device_id}/measurements
  requests: 3376
  failures: 0
  avg: 8 ms
  median: 7 ms
  max: 50 ms

GET /devices/{device_id}/analytics
  requests: 835
  failures: 0
  avg: 6 ms
  median: 5 ms
  max: 34 ms
```
