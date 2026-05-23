USER_10 = {"X-User-Id": "10"}
USER_20 = {"X-User-Id": "20"}


def task_payload(
    title="Подготовить тесты",
    description="Написать интеграционные тесты для основных сценариев",
    status="todo",
    priority=4,
):
    return {
        "title": title,
        "description": description,
        "status": status,
        "priority": priority,
    }


def create_task(client, headers=USER_10, **overrides):
    response = client.post("/tasks", headers=headers, json=task_payload(**overrides))
    assert response.status_code == 201
    return response.json()


def test_create_task_successfully(client):
    response = client.post("/tasks", headers=USER_10, json=task_payload())

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты для основных сценариев",
        "status": "todo",
        "priority": 4,
        "owner_id": 10,
    }


def test_create_task_with_short_title_returns_422(client):
    response = client.post(
        "/tasks",
        headers=USER_10,
        json=task_payload(title="Hi"),
    )

    assert response.status_code == 422


def test_missing_user_header_returns_401(client):
    response = client.get("/tasks")

    assert response.status_code == 401


def test_user_sees_only_own_tasks(client):
    create_task(client, USER_10, title="Задача первого пользователя")
    create_task(client, USER_20, title="Задача второго пользователя")

    response = client.get("/tasks", headers=USER_10)

    assert response.status_code == 200
    assert [task["owner_id"] for task in response.json()] == [10]


def test_filter_tasks_by_status_and_min_priority(client):
    create_task(client, USER_10, title="Низкий todo", status="todo", priority=1)
    create_task(client, USER_10, title="Высокий todo", status="todo", priority=5)
    create_task(client, USER_10, title="Готовая задача", status="done", priority=5)

    response = client.get(
        "/tasks",
        headers=USER_10,
        params={"status": "todo", "min_priority": 3},
    )

    assert response.status_code == 200
    assert [task["title"] for task in response.json()] == ["Высокий todo"]


def test_update_task_status_successfully(client):
    task = create_task(client, USER_10, status="todo")

    response = client.patch(
        f"/tasks/{task['id']}/status",
        headers=USER_10,
        json={"status": "done"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_foreign_or_missing_task_returns_404(client):
    foreign_task = create_task(client, USER_20)

    foreign_response = client.get(f"/tasks/{foreign_task['id']}", headers=USER_10)
    missing_response = client.get("/tasks/999", headers=USER_10)

    assert foreign_response.status_code == 404
    assert missing_response.status_code == 404


def test_delete_task_successfully(client):
    task = create_task(client, USER_10)

    delete_response = client.delete(f"/tasks/{task['id']}", headers=USER_10)
    get_response = client.get(f"/tasks/{task['id']}", headers=USER_10)

    assert delete_response.status_code == 204
    assert delete_response.content == b""
    assert get_response.status_code == 404


def test_health_route(client, monkeypatch):
    monkeypatch.setenv("APP_ENV", "docker")

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "env": "docker"}
