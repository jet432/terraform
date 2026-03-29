from __future__ import annotations

from datetime import datetime, timezone

from app.models.user import UserModel
from app.schemas.auth import RegisterRequest
from app.services.database import Collection
from app.services.errors import BadRequestError, ConflictError, ForbiddenError, UnauthorizedError
from app.services.id_generator import generate_prefixed_id
from app.services.security import create_access_token, hash_password, verify_password


class AuthService:
    def __init__(self, users: Collection, jwt_secret: str, token_expiry_minutes: int) -> None:
        self.users = users
        self.jwt_secret = jwt_secret
        self.token_expiry_minutes = token_expiry_minutes

    async def register(self, payload: RegisterRequest, acting_user: UserModel | None) -> UserModel:
        total_users = await self.users.count({}, None, [])
        if total_users == 0 and payload.role != "admin":
            raise BadRequestError("First registered user must be an admin")
        if total_users > 0 and (acting_user is None or acting_user.role != "admin"):
            raise ForbiddenError("Only admins can register additional users")

        existing = await self.users.get_one({"email": payload.email.lower()})
        if existing:
            raise ConflictError("Email already exists")

        now = datetime.now(timezone.utc)
        user_id = await generate_prefixed_id(self.users, "USR")
        user = UserModel(
            id=user_id,
            email=payload.email.lower(),
            role=payload.role,
            password_hash=hash_password(payload.password),
            managed_team_ids=payload.managed_team_ids,
            metadata=payload.metadata,
            created_at=now,
            updated_at=now,
        )
        await self.users.create(user.model_dump())
        return user

    async def login(self, email: str, password: str) -> tuple[str, UserModel]:
        record = await self.users.get_one({"email": email.lower()})
        if record is None:
            raise UnauthorizedError("Invalid email or password")

        user = UserModel(**record)
        if not verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid email or password")

        token = create_access_token(
            subject=user.id,
            role=user.role,
            secret=self.jwt_secret,
            expires_minutes=self.token_expiry_minutes,
        )
        return token, user

    async def get_user_by_id(self, user_id: str) -> UserModel | None:
        record = await self.users.get_by_id(user_id)
        return UserModel(**record) if record else None
