USER_10 = {"X-User-Id": "10"}
USER_20 = {"X-User-Id": "20"}
ADMIN = {"X-User-Id": "1", "X-User-Role": "admin"}


def task_payload(title, status="todo", priority=3):
    return {
        "title": title,
        "description": None,
        "status": status,
        "priority": priority,
    }


def create_task(client, headers, title, status="todo", priority=3):
    response = client.post(
        "/tasks",
        headers=headers,
        json=task_payload(title, status=status, priority=priority),
    )
    assert response.status_code == 201
    return response.json()


def test_users_me_returns_current_user(client):
    response = client.get("/users/me", headers=USER_10)

    assert response.status_code == 200
    assert response.json() == {"id": 10, "role": "user"}


def test_users_me_without_user_id_returns_401(client):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_regular_user_gets_403_for_admin_stats(client):
    response = client.get("/admin/stats", headers=USER_10)

    assert response.status_code == 403


def test_admin_gets_stats_for_all_tasks(client):
    create_task(client, USER_10, "Первая задача", status="todo")
    create_task(client, USER_20, "Вторая задача", status="done")
    create_task(client, USER_20, "Третья задача", status="in_progress")

    response = client.get("/admin/stats", headers=ADMIN)

    assert response.status_code == 200
    assert response.json() == {
        "total_tasks": 3,
        "by_status": {"todo": 1, "in_progress": 1, "done": 1},
    }


def test_regular_user_cannot_delete_foreign_task_via_tasks_router(client):
    task = create_task(client, USER_20, "Чужая задача")

    delete_response = client.delete(f"/tasks/{task['id']}", headers=USER_10)
    owner_get_response = client.get(f"/tasks/{task['id']}", headers=USER_20)

    assert delete_response.status_code == 404
    assert owner_get_response.status_code == 200


def test_admin_can_delete_foreign_task(client):
    task = create_task(client, USER_20, "Админ удалит")

    delete_response = client.delete(f"/admin/tasks/{task['id']}", headers=ADMIN)
    owner_get_response = client.get(f"/tasks/{task['id']}", headers=USER_20)

    assert delete_response.status_code == 204
    assert owner_get_response.status_code == 404


def test_swagger_routes_are_grouped_by_tags(client):
    response = client.get("/openapi.json")
    schema = response.json()

    route_tags = {
        tag
        for path_item in schema["paths"].values()
        for operation in path_item.values()
        for tag in operation.get("tags", [])
    }

    assert {"tasks", "users", "admin"}.issubset(route_tags)
