def test_bootstrap_registration_and_login(client):
    register_response = client.post(
        "/auth/register",
        json={"email": "admin@example.com", "password": "Password123", "role": "admin"},
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={"email": "admin@example.com", "password": "Password123"},
    )
    assert login_response.status_code == 200
    payload = login_response.json()
    assert payload["token_type"] == "bearer"
    assert payload["role"] == "admin"


def test_only_admin_can_register_after_bootstrap(client):
    client.post("/auth/register", json={"email": "admin@example.com", "password": "Password123", "role": "admin"})
    viewer = client.post("/auth/register", json={"email": "viewer@example.com", "password": "Password123", "role": "viewer"})
    assert viewer.status_code == 403

    login = client.post("/auth/login", json={"email": "admin@example.com", "password": "Password123"})
    token = login.json()["access_token"]

    response = client.post(
        "/auth/register",
        json={"email": "viewer@example.com", "password": "Password123", "role": "viewer"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 201
