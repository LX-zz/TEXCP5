# Контрольная работа №5

FastAPI-приложение для управления задачами, проверки зависимостей и WebSocket-чата с комнатами.

## Структура проекта

```text
app/
  main.py
  dependencies.py
  schemas.py
  storage.py
  routers/
    admin.py
    rooms.py
    tasks.py
    users.py
tests/
  test_dependencies_and_routing.py
  test_tasks.py
  test_websocket.py
Dockerfile
docker-compose.yml
requirements.txt
```

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API будет доступно по адресу:

```text
http://127.0.0.1:8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Запуск тестов

```bash
pytest
```

## Запуск в Docker

```bash
docker compose up --build
```

Проверка пустого списка задач:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Ожидаемый ответ:

```json
[]
```

Проверка состояния приложения:

```bash
curl http://localhost:8000/health
```

В Docker ответ будет:

```json
{
  "status": "ok",
  "env": "docker"
}
```

## Примеры запросов

Создание задачи:

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{
    "title": "Подготовить тесты",
    "description": "Написать интеграционные тесты для основных сценариев",
    "status": "todo",
    "priority": 4
  }'
```

Получение текущего пользователя:

```bash
curl http://localhost:8000/users/me -H "X-User-Id: 10"
```

Admin-статистика:

```bash
curl http://localhost:8000/admin/stats \
  -H "X-User-Id: 1" \
  -H "X-User-Role: admin"
```

WebSocket-комната:

```text
ws://localhost:8000/ws/rooms/python?username=alice
```
