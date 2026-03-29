from dataclasses import dataclass

from app.services.achievement_service import AchievementService
from app.services.analytics_service import AnalyticsService
from app.services.auth_service import AuthService
from app.services.config import Settings
from app.services.database import Database, build_database
from app.services.member_service import MemberService
from app.services.metadata_service import MetadataService
from app.services.team_service import TeamService


@dataclass
class ServiceContainer:
    settings: Settings
    database: Database
    auth_service: AuthService
    team_service: TeamService
    member_service: MemberService
    achievement_service: AchievementService
    analytics_service: AnalyticsService
    metadata_service: MetadataService


async def build_container(settings: Settings) -> ServiceContainer:
    database = await build_database(settings)
    auth_service = AuthService(
        users=database.users,
        jwt_secret=settings.jwt_secret,
        token_expiry_minutes=settings.token_expiry_minutes,
    )
    team_service = TeamService(
        teams=database.teams,
        members=database.members,
        achievements=database.achievements,
    )
    member_service = MemberService(members=database.members, teams=database.teams)
    achievement_service = AchievementService(achievements=database.achievements, teams=database.teams)
    analytics_service = AnalyticsService(
        teams=database.teams,
        members=database.members,
        achievements=database.achievements,
    )
    metadata_service = MetadataService(
        teams=database.teams,
        members=database.members,
        achievements=database.achievements,
    )
    return ServiceContainer(
        settings=settings,
        database=database,
        auth_service=auth_service,
        team_service=team_service,
        member_service=member_service,
        achievement_service=achievement_service,
        analytics_service=analytics_service,
        metadata_service=metadata_service,
    )
