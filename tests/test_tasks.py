def create_task(client, headers, **fields):
    body = {"title": "Task", **fields}
    return client.post("/tasks", json=body, headers=headers)


# ---------- Create ----------
def test_create_task_requires_auth(client):
    response = client.post("/tasks", json={"title": "No token"})
    assert response.status_code == 401


def test_create_task_success(client, make_headers):
    headers = make_headers("alice@example.com")
    my_id = client.get("/auth/me", headers=headers).json()["id"]
    response = create_task(client, headers, title="Learn pytest", description="Write tests")
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Learn pytest"
    assert data["description"] == "Write tests"
    assert data["status"] == "todo"
    assert data["owner_id"] == my_id


def test_create_task_ignores_client_supplied_owner(client, make_headers):
    headers = make_headers("alice@example.com")
    my_id = client.get("/auth/me", headers=headers).json()["id"]
    response = create_task(client, headers, owner_id=999)
    assert response.status_code == 201
    assert response.json()["owner_id"] == my_id


def test_create_task_rejects_empty_title(client, make_headers):
    headers = make_headers("alice@example.com")
    response = create_task(client, headers, title="")
    assert response.status_code == 422


def test_create_task_rejects_invalid_status(client, make_headers):
    headers = make_headers("alice@example.com")
    response = create_task(client, headers, status="banana")
    assert response.status_code == 422


# ---------- Read ----------
def test_list_returns_only_my_tasks(client, make_headers):
    alice = make_headers("alice@example.com")
    bob = make_headers("bob@example.com")
    create_task(client, alice, title="Alice 1")
    create_task(client, alice, title="Alice 2")
    create_task(client, bob, title="Bob 1")

    alice_tasks = client.get("/tasks", headers=alice).json()
    bob_tasks = client.get("/tasks", headers=bob).json()

    assert [t["title"] for t in alice_tasks] == ["Alice 1", "Alice 2"]
    assert [t["title"] for t in bob_tasks] == ["Bob 1"]


def test_get_own_task(client, make_headers):
    headers = make_headers("alice@example.com")
    task_id = create_task(client, headers, title="Mine").json()["id"]
    response = client.get(f"/tasks/{task_id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Mine"


def test_get_other_users_task_returns_404(client, make_headers):
    alice = make_headers("alice@example.com")
    bob = make_headers("bob@example.com")
    task_id = create_task(client, alice).json()["id"]
    response = client.get(f"/tasks/{task_id}", headers=bob)
    assert response.status_code == 404


# ---------- Update ----------
def test_update_changes_only_sent_fields(client, make_headers):
    headers = make_headers("alice@example.com")
    task_id = create_task(
        client, headers, title="Original", description="Keep me"
    ).json()["id"]
    response = client.patch(f"/tasks/{task_id}", json={"status": "done"}, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "done"
    assert data["title"] == "Original"
    assert data["description"] == "Keep me"


def test_update_other_users_task_returns_404(client, make_headers):
    alice = make_headers("alice@example.com")
    bob = make_headers("bob@example.com")
    task_id = create_task(client, alice, title="Alice's").json()["id"]
    response = client.patch(f"/tasks/{task_id}", json={"title": "Hacked"}, headers=bob)
    assert response.status_code == 404
    unchanged = client.get(f"/tasks/{task_id}", headers=alice).json()
    assert unchanged["title"] == "Alice's"


def test_update_rejects_null_title(client, make_headers):
    headers = make_headers("alice@example.com")
    task_id = create_task(client, headers).json()["id"]
    response = client.patch(f"/tasks/{task_id}", json={"title": None}, headers=headers)
    assert response.status_code == 422


def test_update_rejects_empty_title(client, make_headers):
    headers = make_headers("alice@example.com")
    task_id = create_task(client, headers).json()["id"]
    response = client.patch(f"/tasks/{task_id}", json={"title": ""}, headers=headers)
    assert response.status_code == 422


# ---------- Delete ----------
def test_delete_own_task(client, make_headers):
    headers = make_headers("alice@example.com")
    task_id = create_task(client, headers).json()["id"]
    response = client.delete(f"/tasks/{task_id}", headers=headers)
    assert response.status_code == 204
    assert client.get(f"/tasks/{task_id}", headers=headers).status_code == 404


def test_delete_other_users_task_returns_404_and_keeps_task(client, make_headers):
    alice = make_headers("alice@example.com")
    bob = make_headers("bob@example.com")
    task_id = create_task(client, alice).json()["id"]
    response = client.delete(f"/tasks/{task_id}", headers=bob)
    assert response.status_code == 404
    assert client.get(f"/tasks/{task_id}", headers=alice).status_code == 200


# ---------- Filtering and pagination ----------
def test_filter_by_status(client, make_headers):
    headers = make_headers("alice@example.com")
    create_task(client, headers, title="A", status="todo")
    create_task(client, headers, title="B", status="done")
    create_task(client, headers, title="C", status="done")

    response = client.get("/tasks", params={"status": "done"}, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(t["status"] == "done" for t in data)


def test_filter_rejects_invalid_status(client, make_headers):
    headers = make_headers("alice@example.com")
    response = client.get("/tasks", params={"status": "banana"}, headers=headers)
    assert response.status_code == 422


def test_pagination_limit_and_skip(client, make_headers):
    headers = make_headers("alice@example.com")
    for i in range(5):
        create_task(client, headers, title=f"Task {i}")

    page1 = client.get("/tasks", params={"limit": 2, "skip": 0}, headers=headers).json()
    page2 = client.get("/tasks", params={"limit": 2, "skip": 2}, headers=headers).json()
    page3 = client.get("/tasks", params={"limit": 2, "skip": 4}, headers=headers).json()

    assert [len(page1), len(page2), len(page3)] == [2, 2, 1]
    all_ids = [t["id"] for t in page1 + page2 + page3]
    assert len(set(all_ids)) == 5


def test_invalid_pagination_params_rejected(client, make_headers):
    headers = make_headers("alice@example.com")
    assert client.get("/tasks", params={"limit": 101}, headers=headers).status_code == 422
    assert client.get("/tasks", params={"limit": 0}, headers=headers).status_code == 422
    assert client.get("/tasks", params={"skip": -1}, headers=headers).status_code == 422