# Device Statistics Service

Данные хранятся в PostgreSQL. Для асинхронного расчета аналитики используется Celery, а Redis нужен как очередь задач и хранилище результатов Celery.

## Что умеет сервис

- принимает показания устройства в формате `{"x": float, "y": float, "z": float}`;
- сохраняет показания в PostgreSQL вместе с временем записи и id устройства;
- считает статистику по устройству за период или за все время;
- считает `min`, `max`, `count`, `sum`, `median`;
- поддерживает пользователей и привязку устройств к пользователям;
- считает аналитику по пользователю: общую по всем устройствам и отдельно по каждому устройству;
- поддерживает асинхронный расчет аналитики через Celery;
- запускается через Docker Compose;
- есть нагрузочный тест через Locust.

## Запуск

```bash
docker compose up --build
```

После запуска:

- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

Остановить сервис:

```bash
docker compose down
```

Остановить сервис и удалить данные PostgreSQL:

```bash
docker compose down -v
```

## User actions

### `POST /users`

Создает пользователя.

Пример тела запроса:

```json
{
  "name": "Alice"
}
```

Пример ответа:

```json
{
  "id": 1,
  "name": "Alice"
}
```

### `GET /users`

Возвращает список пользователей.

Можно передать параметры:

```text
limit=100
offset=0
```

Пример:

```bash
curl "http://localhost:8000/users?limit=10&offset=0"
```

### `GET /users/{user_id}`

Возвращает одного пользователя по id.

Пример:

```bash
curl http://localhost:8000/users/1
```

## Device actions

### `POST /devices`

Создает устройство без привязки к пользователю.

Пример тела запроса:

```json
{
  "id": "sensor-1"
}
```

### `GET /devices`

Возвращает список устройств.

Можно передать параметры:

```text
limit=100
offset=0
```

Пример:

```bash
curl "http://localhost:8000/devices?limit=10&offset=0"
```

### `GET /devices/{device_id}`

Возвращает устройство по id.

Пример:

```bash
curl http://localhost:8000/devices/sensor-1
```

### `POST /users/{user_id}/devices`

Создает устройство и привязывает его к пользователю. Если устройство уже есть, оно будет привязано к этому пользователю.

Пример тела запроса:

```json
{
  "id": "sensor-1"
}
```

Пример:

```bash
curl -X POST http://localhost:8000/users/1/devices \
  -H "Content-Type: application/json" \
  -d "{\"id\":\"sensor-1\"}"
```

## Analytics/Measurement actions

### `POST /devices/{device_id}/measurements`

Сохраняет показание устройства. Если устройства еще нет, оно создается автоматически.

Время записи ставится сервером автоматически.

Пример тела запроса:

```json
{
  "x": 1.5,
  "y": 2.0,
  "z": 3.5
}
```

Пример:

```bash
curl -X POST http://localhost:8000/devices/sensor-1/measurements \
  -H "Content-Type: application/json" \
  -d "{\"x\":1.5,\"y\":2.0,\"z\":3.5}"
```

### `GET /devices/{device_id}/analytics`

Возвращает статистику по устройству.

Если период не передан, статистика считается за все время.

Параметры периода:

```text
period_from=2026-05-20T00:00:00Z
period_to=2026-05-21T00:00:00Z
```

Пример:

```bash
curl "http://localhost:8000/devices/sensor-1/analytics"
```

Пример ответа:

```json
{
  "device_id": "sensor-1",
  "period_from": null,
  "period_to": null,
  "metrics": {
    "x": {
      "min": 0,
      "max": 10,
      "count": 3,
      "sum": 11,
      "median": 1
    },
    "y": {
      "min": 0,
      "max": 10,
      "count": 3,
      "sum": 11,
      "median": 1
    },
    "z": {
      "min": 0,
      "max": 10,
      "count": 3,
      "sum": 11,
      "median": 1
    }
  }
}
```

### `GET /users/{user_id}/analytics`

Возвращает аналитику по пользователю.

В ответе есть:

- `aggregate` - общая статистика по всем устройствам пользователя;
- `devices` - статистика отдельно по каждому устройству.

Пример:

```bash
curl "http://localhost:8000/users/1/analytics"
```

### `POST /analytics/tasks/devices/{device_id}`

Создает Celery-задачу на расчет аналитики по устройству.

Пример:

```bash
curl -X POST "http://localhost:8000/analytics/tasks/devices/sensor-1"
```

Пример ответа:

```json
{
  "task_id": "120fe23a-41ed-424d-9315-940b5ed17d6c",
  "status": "PENDING",
  "result": null
}
```

### `POST /analytics/tasks/users/{user_id}`

Создает Celery-задачу на расчет аналитики по пользователю.

Пример:

```bash
curl -X POST "http://localhost:8000/analytics/tasks/users/1"
```

### `GET /analytics/tasks/{task_id}`

Возвращает статус и результат Celery-задачи.

Пример:

```bash
curl http://localhost:8000/analytics/tasks/120fe23a-41ed-424d-9315-940b5ed17d6c
```

## Нагрузочное тестирование

Файл для Locust: `locustfile.py`.

Запуск через контейнер API:

```bash
docker compose exec -T api locust -f locustfile.py --host http://localhost:8000 --headless -u 20 -r 5 -t 30s
```

Результат теста:

```text
Total requests: 4231
Failures: 0
Aggregated throughput: 142.87 req/s
Median response time: 7 ms
```

Подробности лежат в `LOAD_TEST_RESULTS.md`.

## Стек

- Python 3.11
- FastAPI
- PostgreSQL
- SQLAlchemy
- Celery
- Redis
- Docker Compose
- Locust
