"""Plan-based quota enforcement for analysis-consuming endpoints."""

from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.constants import PlanType
from core.exceptions import QuotaExceededException
from models.user import User
from repositories.report_repository import ReportRepository


async def enforce_monthly_quota(user: User, session: AsyncSession) -> None:
    """
    Raise QuotaExceededException if the user is on the Free plan and has
    already used up their monthly analysis quota.

    Pro and Enterprise plans are unlimited, so this is a no-op for them.
    """
    if user.plan != PlanType.FREE:
        return

    report_repo = ReportRepository(session)
    start_of_month = datetime.utcnow().replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    )
    used = await report_repo.count_by_user_id_since(user.id, start_of_month)

    if used >= settings.FREE_PLAN_MONTHLY_LIMIT:
        raise QuotaExceededException(
            message=(
                f"You've used all {settings.FREE_PLAN_MONTHLY_LIMIT} analyses "
                "included in the Free plan this month. Upgrade to Pro for "
                "unlimited analyses."
            ),
            details={
                "plan": user.plan.value,
                "limit": settings.FREE_PLAN_MONTHLY_LIMIT,
                "used": used,
            },
        )


async def get_quota_status(user: User, session: AsyncSession) -> dict:
    """Return the user's current plan usage — used by the profile/stats endpoints."""
    if user.plan != PlanType.FREE:
        return {"plan": user.plan.value, "limit": None, "used": None, "remaining": None}

    report_repo = ReportRepository(session)
    start_of_month = datetime.utcnow().replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    )
    used = await report_repo.count_by_user_id_since(user.id, start_of_month)
    limit = settings.FREE_PLAN_MONTHLY_LIMIT

    return {
        "plan": user.plan.value,
        "limit": limit,
        "used": used,
        "remaining": max(0, limit - used),
    }
