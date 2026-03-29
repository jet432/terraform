import pytest

from app.services.analytics_service import AnalyticsService
from app.services.database import InMemoryCollection


@pytest.mark.asyncio
async def test_non_direct_ratio_boundary_strictly_greater_than_20_percent():
    teams = InMemoryCollection()
    members = InMemoryCollection()
    achievements = InMemoryCollection()
    service = AnalyticsService(teams=teams, members=members, achievements=achievements)

    await teams.create({"id": "t1", "name": "Team 1", "location": "NYC", "leader_id": None})
    await teams.create({"id": "t2", "name": "Team 2", "location": "NYC", "leader_id": None})

    # Team 1 -> 1/5 non-direct (20%) should NOT match.
    for idx in range(5):
        await members.create(
            {
                "id": f"t1m{idx}",
                "name": f"T1M{idx}",
                "role": "Engineer",
                "team_id": "t1",
                "is_direct_staff": idx != 0,
            }
        )

    # Team 2 -> 2/5 non-direct (40%) should match.
    for idx in range(5):
        await members.create(
            {
                "id": f"t2m{idx}",
                "name": f"T2M{idx}",
                "role": "Engineer",
                "team_id": "t2",
                "is_direct_staff": idx > 1,
            }
        )

    result = await service.teams_with_high_non_direct_staff_ratio(0.2)
    assert result["count"] == 1
    assert result["teams"][0]["id"] == "t2"
