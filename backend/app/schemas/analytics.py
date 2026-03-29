from pydantic import BaseModel


class AnalyticsResult(BaseModel):
    count: int
    teams: list[dict]


class MonthlyAchievementItem(BaseModel):
    team_id: str
    total_achievements: int
    descriptions: list[str]


class MonthlyAchievementSummary(BaseModel):
    count: int
    summary: list[MonthlyAchievementItem]
