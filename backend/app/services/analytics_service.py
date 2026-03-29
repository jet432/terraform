from collections import defaultdict

from app.services.database import Collection


class AnalyticsService:
    def __init__(self, teams: Collection, members: Collection, achievements: Collection) -> None:
        self.teams = teams
        self.members = members
        self.achievements = achievements

    async def _all_teams(self) -> list[dict]:
        return await self.teams.list({}, None, [], 0, 10000)

    async def _all_members(self) -> list[dict]:
        return await self.members.list({}, None, [], 0, 10000)

    async def teams_with_non_colocated_leaders(self) -> dict:
        teams = await self._all_teams()
        members = {member["id"]: member for member in await self._all_members()}

        results: list[dict] = []
        for team in teams:
            leader_id = team.get("leader_id")
            if not leader_id:
                continue
            leader = members.get(leader_id)
            if not leader:
                continue
            leader_location = leader.get("metadata", {}).get("location")
            if leader_location and str(leader_location).lower() != str(team.get("location", "")).lower():
                results.append(team)

        return {"count": len(results), "teams": results}

    async def teams_with_non_direct_staff_leaders(self) -> dict:
        teams = await self._all_teams()
        members = {member["id"]: member for member in await self._all_members()}

        results = []
        for team in teams:
            leader_id = team.get("leader_id")
            if not leader_id:
                continue
            leader = members.get(leader_id)
            if leader and not leader.get("is_direct_staff", True):
                results.append(team)

        return {"count": len(results), "teams": results}

    async def teams_with_high_non_direct_staff_ratio(self, threshold: float) -> dict:
        teams = await self._all_teams()
        members = await self._all_members()

        members_by_team: dict[str, list[dict]] = defaultdict(list)
        for member in members:
            members_by_team[member["team_id"]].append(member)

        result = []
        for team in teams:
            team_members = members_by_team.get(team["id"], [])
            if not team_members:
                continue
            non_direct_count = len([member for member in team_members if not member.get("is_direct_staff", True)])
            ratio = non_direct_count / len(team_members)
            if ratio > threshold:
                result.append({**team, "ratio": round(ratio, 4)})

        return {"count": len(result), "teams": result}

    async def teams_reporting_to_org_leader(self, org_leader_id: str | None = None) -> dict:
        teams = await self._all_teams()
        members = {member["id"]: member for member in await self._all_members()}

        result = []
        for team in teams:
            leader_id = team.get("leader_id")
            if not leader_id:
                continue
            leader = members.get(leader_id)
            if leader is None:
                continue

            reported_to = leader.get("reports_to_member_id")
            if org_leader_id:
                if reported_to == org_leader_id:
                    result.append(team)
            elif reported_to:
                result.append(team)

        return {"count": len(result), "teams": result}

    async def monthly_achievements_summary(self, month: str | None = None) -> dict:
        filters = {"month": month} if month else {}
        achievements = await self.achievements.list(filters, None, [], 0, 10000)

        grouped: dict[str, dict] = defaultdict(lambda: {"team_id": "", "total_achievements": 0, "descriptions": []})
        for achievement in achievements:
            key = achievement["team_id"]
            grouped[key]["team_id"] = key
            grouped[key]["total_achievements"] += 1
            grouped[key]["descriptions"].append(achievement["description"])

        summary = list(grouped.values())
        return {"count": len(summary), "summary": summary}
