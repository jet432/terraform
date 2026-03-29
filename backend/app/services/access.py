from app.models.user import UserModel
from app.services.errors import ForbiddenError


def ensure_role(user: UserModel, allowed_roles: tuple[str, ...]) -> None:
    if user.role not in allowed_roles:
        raise ForbiddenError("You do not have permission to access this resource")


def ensure_team_scope(user: UserModel, team_id: str) -> None:
    if user.role == "admin":
        return
    if user.role == "manager" and team_id in user.managed_team_ids:
        return
    raise ForbiddenError("You do not have access to this team")
