import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str
    jwt_secret: str
    token_expiry_minutes: int
    database_mode: str
    mongo_uri: str
    mongo_db_name: str
    cors_origins: list[str]


DEFAULTS = Settings(
    app_name="Team Management API",
    jwt_secret="change-me-in-production",
    token_expiry_minutes=60,
    database_mode="memory",
    mongo_uri="mongodb://localhost:27017",
    mongo_db_name="employee_app",
    cors_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
)


def load_settings() -> Settings:
    cors_raw = os.getenv("CORS_ORIGINS", ",".join(DEFAULTS.cors_origins))
    cors_origins = [item.strip() for item in cors_raw.split(",") if item.strip()]
    return Settings(
        app_name=os.getenv("APP_NAME", DEFAULTS.app_name),
        jwt_secret=os.getenv("JWT_SECRET", DEFAULTS.jwt_secret),
        token_expiry_minutes=int(os.getenv("TOKEN_EXPIRY_MINUTES", str(DEFAULTS.token_expiry_minutes))),
        database_mode=os.getenv("DATABASE_MODE", DEFAULTS.database_mode).lower(),
        mongo_uri=os.getenv("MONGO_URI", DEFAULTS.mongo_uri),
        mongo_db_name=os.getenv("MONGO_DB_NAME", DEFAULTS.mongo_db_name),
        cors_origins=cors_origins or DEFAULTS.cors_origins,
    )
