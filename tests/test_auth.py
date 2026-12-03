def test_signup_success(client):
    response = client.post(
        "/auth/signup", json={"email": "a@example.com", "password": "secret123"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "a@example.com"
    assert "id" in data
    assert "password" not in data
    assert "hashed_password" not in data


def test_signup_duplicate_email(client):
    body = {"email": "a@example.com", "password": "secret123"}
    client.post("/auth/signup", json=body)
    response = client.post("/auth/signup", json=body)
    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


def test_signup_duplicate_email_ignores_case(client):
    client.post("/auth/signup", json={"email": "a@example.com", "password": "secret123"})
    response = client.post(
        "/auth/signup", json={"email": "A@Example.com", "password": "secret123"}
    )
    assert response.status_code == 409


def test_signup_rejects_short_password(client):
    response = client.post(
        "/auth/signup", json={"email": "a@example.com", "password": "123"}
    )
    assert response.status_code == 422


def test_login_success(client):
    client.post("/auth/signup", json={"email": "a@example.com", "password": "secret123"})
    response = client.post(
        "/auth/login", data={"username": "a@example.com", "password": "secret123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    assert data["access_token"]


def test_login_wrong_password(client):
    client.post("/auth/signup", json={"email": "a@example.com", "password": "secret123"})
    response = client.post(
        "/auth/login", data={"username": "a@example.com", "password": "wrongpass1"}
    )
    assert response.status_code == 401


def test_login_unknown_email_gives_same_error(client):
    client.post("/auth/signup", json={"email": "a@example.com", "password": "secret123"})
    wrong_password = client.post(
        "/auth/login", data={"username": "a@example.com", "password": "wrongpass1"}
    )
    unknown_email = client.post(
        "/auth/login", data={"username": "nobody@example.com", "password": "secret123"}
    )
    assert unknown_email.status_code == 401
    assert unknown_email.json() == wrong_password.json()


def test_me_requires_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_with_valid_token(client, make_headers):
    headers = make_headers("a@example.com")
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["email"] == "a@example.com"


def test_me_rejects_garbage_token(client):
    response = client.get("/auth/me", headers={"Authorization": "Bearer not.a.token"})
    assert response.status_code == 401