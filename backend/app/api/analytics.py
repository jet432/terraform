from fastapi import APIRouter, Depends, Query

from app.api.deps import get_container, get_current_user
from app.models.user import UserModel
from app.schemas.analytics import AnalyticsResult, MonthlyAchievementSummary
from app.services.container import ServiceContainer

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/non-colocated-leaders", response_model=AnalyticsResult)
async def non_colocated_leaders(
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> AnalyticsResult:
    result = await container.analytics_service.teams_with_non_colocated_leaders()
    return AnalyticsResult(**result)


@router.get("/leaders-non-direct-staff", response_model=AnalyticsResult)
async def leaders_non_direct_staff(
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> AnalyticsResult:
    result = await container.analytics_service.teams_with_non_direct_staff_leaders()
    return AnalyticsResult(**result)


@router.get("/high-non-direct-staff-ratio", response_model=AnalyticsResult)
async def high_non_direct_staff_ratio(
    threshold: float = Query(default=0.2, gt=0, le=1),
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> AnalyticsResult:
    result = await container.analytics_service.teams_with_high_non_direct_staff_ratio(threshold)
    return AnalyticsResult(**result)


@router.get("/reporting-to-org-leader", response_model=AnalyticsResult)
async def reporting_to_org_leader(
    org_leader_id: str | None = None,
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> AnalyticsResult:
    result = await container.analytics_service.teams_reporting_to_org_leader(org_leader_id)
    return AnalyticsResult(**result)


@router.get("/monthly-achievements-summary", response_model=MonthlyAchievementSummary)
async def monthly_achievements_summary(
    month: str | None = Query(default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
    container: ServiceContainer = Depends(get_container),
    _: UserModel = Depends(get_current_user),
) -> MonthlyAchievementSummary:
    result = await container.analytics_service.monthly_achievements_summary(month)
    return MonthlyAchievementSummary(**result)
