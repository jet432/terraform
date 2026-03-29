from typing import Callable

from fastapi import Depends, Header, Request

from app.models.user import UserModel
from app.services.access import ensure_role
from app.services.container import ServiceContainer
from app.services.errors import UnauthorizedError
from app.services.security import decode_access_token


def get_container(request: Request) -> ServiceContainer:
    return request.app.state.container


def _extract_bearer_token(authorization: str | None) -> str | None:
    if not authorization:
        return None
    prefix = "bearer "
    if not authorization.lower().startswith(prefix):
        raise UnauthorizedError("Invalid authorization header")
    return authorization[len(prefix) :]


async def get_optional_current_user(
    container: ServiceContainer = Depends(get_container),
    authorization: str | None = Header(default=None),
) -> UserModel | None:
    token = _extract_bearer_token(authorization)
    if token is None:
        return None

    payload = decode_access_token(token, container.settings.jwt_secret)
    user_id = payload.get("sub")
    if not isinstance(user_id, str):
        raise UnauthorizedError("Invalid authentication token")

    user = await container.auth_service.get_user_by_id(user_id)
    if user is None:
        raise UnauthorizedError("Authenticated user not found")
    return user


async def get_current_user(user: UserModel | None = Depends(get_optional_current_user)) -> UserModel:
    if user is None:
        raise UnauthorizedError("Authentication required")
    return user


def require_roles(*roles: str) -> Callable:
    async def dependency(user: UserModel = Depends(get_current_user)) -> UserModel:
        ensure_role(user, tuple(roles))
        return user

    return dependency
