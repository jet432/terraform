def _admin_token(client):
    client.post("/auth/register", json={"email": "admin@example.com", "password": "Password123", "role": "admin"})
    login = client.post("/auth/login", json={"email": "admin@example.com", "password": "Password123"})
    return login.json()["access_token"]


def test_team_member_achievement_crud_flow(client):
    token = _admin_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    team = client.post("/teams", json={"name": "Data Ops", "location": "New York", "metadata": {}}, headers=headers)
    assert team.status_code == 201
    team_id = team.json()["id"]

    member = client.post(
        "/members",
        json={
            "name": "Alex Leader",
            "role": "Lead",
            "team_id": team_id,
            "is_leader": True,
            "is_direct_staff": False,
            "reports_to_member_id": None,
            "metadata": {"location": "Boston"},
        },
        headers=headers,
    )
    assert member.status_code == 201
    member_id = member.json()["id"]
    member_get = client.get(f"/members/{member_id}", headers=headers)
    assert member_get.status_code == 200

    team_update = client.put(
        f"/teams/{team_id}",
        json={"leader_id": member_id, "location": "Chicago"},
        headers=headers,
    )
    assert team_update.status_code == 200
    team_get = client.get(f"/teams/{team_id}", headers=headers)
    assert team_get.status_code == 200

    metadata_update = client.put(
        f"/metadata/teams/{team_id}",
        json={"metadata": {"cost_center": "ops-01"}},
        headers=headers,
    )
    assert metadata_update.status_code == 200
    assert metadata_update.json()["metadata"]["cost_center"] == "ops-01"
    metadata_get = client.get(f"/metadata/teams/{team_id}", headers=headers)
    assert metadata_get.status_code == 200

    achievement = client.post(
        "/achievements",
        json={"team_id": team_id, "month": "2026-01", "description": "Shipped onboarding", "metadata": {}},
        headers=headers,
    )
    assert achievement.status_code == 201
    achievement_id = achievement.json()["id"]
    achievement_get = client.get(f"/achievements/{achievement_id}", headers=headers)
    assert achievement_get.status_code == 200

    listed = client.get("/teams", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["total"] >= 1

    deleted_achievement = client.delete(f"/achievements/{achievement_id}", headers=headers)
    assert deleted_achievement.status_code == 204

    deleted_member = client.delete(f"/members/{member_id}", headers=headers)
    assert deleted_member.status_code == 204

    deleted_team = client.delete(f"/teams/{team_id}", headers=headers)
    assert deleted_team.status_code == 204


def test_manager_is_scoped_to_managed_team_ids(client):
    admin_token = _admin_token(client)
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    team_a = client.post("/teams", json={"name": "Alpha", "location": "NYC", "metadata": {}}, headers=admin_headers)
    team_b = client.post("/teams", json={"name": "Beta", "location": "LA", "metadata": {}}, headers=admin_headers)
    assert team_a.status_code == 201
    assert team_b.status_code == 201

    manager = client.post(
        "/auth/register",
        json={
            "email": "manager@example.com",
            "password": "Password123",
            "role": "manager",
            "managed_team_ids": [team_a.json()["id"]],
            "metadata": {},
        },
        headers=admin_headers,
    )
    assert manager.status_code == 201

    manager_login = client.post(
        "/auth/login",
        json={"email": "manager@example.com", "password": "Password123"},
    )
    manager_headers = {"Authorization": f"Bearer {manager_login.json()['access_token']}"}

    allowed = client.post(
        "/members",
        json={
            "name": "Scoped Member",
            "role": "Engineer",
            "team_id": team_a.json()["id"],
            "is_leader": False,
            "is_direct_staff": True,
            "metadata": {},
        },
        headers=manager_headers,
    )
    assert allowed.status_code == 201

    denied = client.post(
        "/members",
        json={
            "name": "Out of Scope",
            "role": "Engineer",
            "team_id": team_b.json()["id"],
            "is_leader": False,
            "is_direct_staff": True,
            "metadata": {},
        },
        headers=manager_headers,
    )
    assert denied.status_code == 403


def test_viewer_cannot_write_and_auth_is_required(client):
    admin_token = _admin_token(client)
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    team = client.post("/teams", json={"name": "Gamma", "location": "SF", "metadata": {}}, headers=admin_headers)
    assert team.status_code == 201

    viewer = client.post(
        "/auth/register",
        json={"email": "viewer@example.com", "password": "Password123", "role": "viewer"},
        headers=admin_headers,
    )
    assert viewer.status_code == 201

    viewer_login = client.post("/auth/login", json={"email": "viewer@example.com", "password": "Password123"})
    viewer_headers = {"Authorization": f"Bearer {viewer_login.json()['access_token']}"}

    viewer_create = client.post(
        "/members",
        json={
            "name": "Read Only",
            "role": "Analyst",
            "team_id": team.json()["id"],
            "is_leader": False,
            "is_direct_staff": True,
            "metadata": {},
        },
        headers=viewer_headers,
    )
    assert viewer_create.status_code == 403

    anonymous_list = client.get("/teams")
    assert anonymous_list.status_code == 401
