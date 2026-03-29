def _seed_data(client):
    client.post("/auth/register", json={"email": "admin@example.com", "password": "Password123", "role": "admin"})
    login = client.post("/auth/login", json={"email": "admin@example.com", "password": "Password123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    team_1 = client.post("/teams", json={"name": "North", "location": "New York", "metadata": {}}, headers=headers).json()
    team_2 = client.post("/teams", json={"name": "South", "location": "Austin", "metadata": {}}, headers=headers).json()

    leader_1 = client.post(
        "/members",
        json={
            "name": "Leader 1",
            "role": "Lead",
            "team_id": team_1["id"],
            "is_leader": True,
            "is_direct_staff": False,
            "metadata": {"location": "Boston"},
        },
        headers=headers,
    ).json()

    leader_2 = client.post(
        "/members",
        json={
            "name": "Leader 2",
            "role": "Lead",
            "team_id": team_2["id"],
            "is_leader": True,
            "is_direct_staff": True,
            "metadata": {"location": "Austin"},
        },
        headers=headers,
    ).json()

    client.put(f"/teams/{team_1['id']}", json={"leader_id": leader_1["id"]}, headers=headers)
    client.put(f"/teams/{team_2['id']}", json={"leader_id": leader_2["id"]}, headers=headers)

    client.post(
        "/members",
        json={
            "name": "Engineer 1",
            "role": "Engineer",
            "team_id": team_1["id"],
            "is_leader": False,
            "is_direct_staff": True,
            "reports_to_member_id": leader_2["id"],
            "metadata": {},
        },
        headers=headers,
    )

    client.put(
        f"/members/{leader_1['id']}",
        json={"reports_to_member_id": leader_2["id"]},
        headers=headers,
    )

    client.post(
        "/achievements",
        json={"team_id": team_1["id"], "month": "2026-02", "description": "Closed Q1 goals", "metadata": {}},
        headers=headers,
    )

    client.post(
        "/achievements",
        json={"team_id": team_1["id"], "month": "2026-02", "description": "Improved SLA", "metadata": {}},
        headers=headers,
    )

    return headers, leader_2["id"]


def test_analytics_endpoints(client):
    headers, org_leader_id = _seed_data(client)

    non_colocated = client.get("/analytics/non-colocated-leaders", headers=headers)
    assert non_colocated.status_code == 200
    assert non_colocated.json()["count"] == 1

    non_direct = client.get("/analytics/leaders-non-direct-staff", headers=headers)
    assert non_direct.status_code == 200
    assert non_direct.json()["count"] == 1

    ratio = client.get("/analytics/high-non-direct-staff-ratio?threshold=0.2", headers=headers)
    assert ratio.status_code == 200
    assert ratio.json()["count"] >= 1

    reporting = client.get(f"/analytics/reporting-to-org-leader?org_leader_id={org_leader_id}", headers=headers)
    assert reporting.status_code == 200
    assert reporting.json()["count"] >= 1

    monthly = client.get("/analytics/monthly-achievements-summary?month=2026-02", headers=headers)
    assert monthly.status_code == 200
    assert monthly.json()["count"] >= 1
