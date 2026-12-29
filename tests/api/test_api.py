import pytest


@pytest.mark.smoke
def test_health(api):
    response = api.get("/api/health")
    assert response.status == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.smoke
def test_login_returns_token(api, credentials):
    response = api.post("/api/login", data=credentials)
    assert response.status == 200
    assert response.json()["token"]


def test_login_with_wrong_password(api, credentials):
    response = api.post("/api/login", data={**credentials, "password": "wrong"})
    assert response.status == 401


def test_tasks_need_login(api):
    assert api.get("/api/tasks").status == 401


@pytest.mark.smoke
def test_create_task(auth_api):
    response = auth_api.post("/api/tasks", data={"title": "Write test plan", "priority": "high"})
    assert response.status == 201
    task = response.json()
    assert task["title"] == "Write test plan"
    assert task["priority"] == "high"
    assert task["done"] is False
    assert auth_api.get("/api/tasks").json() == [task]


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": "   "},
        {"title": "x" * 61},
        {"title": "Valid", "priority": "urgent"},
    ],
    ids=["no-title", "blank-title", "61-characters", "bad-priority"],
)
def test_create_task_validation(auth_api, payload):
    response = auth_api.post("/api/tasks", data=payload)
    assert response.status == 400
    assert auth_api.get("/api/tasks").json() == []


def test_title_of_60_characters_is_accepted(auth_api):
    assert auth_api.post("/api/tasks", data={"title": "x" * 60}).status == 201


def test_update_and_delete_task(auth_api):
    task_id = auth_api.post("/api/tasks", data={"title": "Temporary"}).json()["id"]

    updated = auth_api.patch(f"/api/tasks/{task_id}", data={"done": True})
    assert updated.status == 200
    assert updated.json()["done"] is True

    assert auth_api.delete(f"/api/tasks/{task_id}").status == 204
    assert auth_api.get("/api/tasks").json() == []


def test_missing_task_returns_404(auth_api):
    assert auth_api.delete("/api/tasks/999").status == 404
