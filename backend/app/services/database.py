from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Protocol

from app.services.config import Settings

try:
    from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection
except ImportError:  # pragma: no cover - optional dependency for mongo runtime
    AsyncIOMotorClient = None
    AsyncIOMotorCollection = Any


class Collection(Protocol):
    async def list(
        self,
        filters: dict[str, Any],
        search: str | None,
        search_fields: list[str],
        skip: int,
        limit: int,
    ) -> list[dict[str, Any]]: ...

    async def count(self, filters: dict[str, Any], search: str | None, search_fields: list[str]) -> int: ...

    async def get_by_id(self, item_id: str) -> dict[str, Any] | None: ...

    async def get_one(self, filters: dict[str, Any]) -> dict[str, Any] | None: ...

    async def create(self, item: dict[str, Any]) -> dict[str, Any]: ...

    async def update(self, item_id: str, data: dict[str, Any]) -> dict[str, Any] | None: ...

    async def delete(self, item_id: str) -> bool: ...


class InMemoryCollection:
    def __init__(self) -> None:
        self._items: dict[str, dict[str, Any]] = {}

    def _matches(self, item: dict[str, Any], filters: dict[str, Any]) -> bool:
        for key, value in filters.items():
            if value is None:
                continue
            if item.get(key) != value:
                return False
        return True

    def _search_matches(self, item: dict[str, Any], search: str | None, search_fields: list[str]) -> bool:
        if not search:
            return True
        needle = search.lower()
        for field in search_fields:
            candidate = str(item.get(field, "")).lower()
            if needle in candidate:
                return True
        return False

    async def list(
        self,
        filters: dict[str, Any],
        search: str | None,
        search_fields: list[str],
        skip: int,
        limit: int,
    ) -> list[dict[str, Any]]:
        records = [item for item in self._items.values() if self._matches(item, filters)]
        records = [item for item in records if self._search_matches(item, search, search_fields)]
        records.sort(key=lambda item: str(item.get("created_at", "")), reverse=True)
        return records[skip : skip + limit]

    async def count(self, filters: dict[str, Any], search: str | None, search_fields: list[str]) -> int:
        records = [item for item in self._items.values() if self._matches(item, filters)]
        return len([item for item in records if self._search_matches(item, search, search_fields)])

    async def get_by_id(self, item_id: str) -> dict[str, Any] | None:
        return self._items.get(item_id)

    async def get_one(self, filters: dict[str, Any]) -> dict[str, Any] | None:
        for item in self._items.values():
            if self._matches(item, filters):
                return item
        return None

    async def create(self, item: dict[str, Any]) -> dict[str, Any]:
        self._items[item["id"]] = item
        return item

    async def update(self, item_id: str, data: dict[str, Any]) -> dict[str, Any] | None:
        existing = self._items.get(item_id)
        if not existing:
            return None
        updated = {**existing, **data, "updated_at": datetime.now(timezone.utc)}
        self._items[item_id] = updated
        return updated

    async def delete(self, item_id: str) -> bool:
        if item_id not in self._items:
            return False
        del self._items[item_id]
        return True


class MongoCollection:
    def __init__(self, collection: AsyncIOMotorCollection) -> None:
        self.collection = collection

    def _build_query(self, filters: dict[str, Any], search: str | None, search_fields: list[str]) -> dict[str, Any]:
        query: dict[str, Any] = {key: value for key, value in filters.items() if value is not None}
        if search and search_fields:
            query["$or"] = [{field: {"$regex": search, "$options": "i"}} for field in search_fields]
        return query

    async def list(
        self,
        filters: dict[str, Any],
        search: str | None,
        search_fields: list[str],
        skip: int,
        limit: int,
    ) -> list[dict[str, Any]]:
        query = self._build_query(filters, search, search_fields)
        cursor = self.collection.find(query, {"_id": 0}).skip(skip).limit(limit)
        return [record async for record in cursor]

    async def count(self, filters: dict[str, Any], search: str | None, search_fields: list[str]) -> int:
        query = self._build_query(filters, search, search_fields)
        return int(await self.collection.count_documents(query))

    async def get_by_id(self, item_id: str) -> dict[str, Any] | None:
        return await self.collection.find_one({"id": item_id}, {"_id": 0})

    async def get_one(self, filters: dict[str, Any]) -> dict[str, Any] | None:
        return await self.collection.find_one(filters, {"_id": 0})

    async def create(self, item: dict[str, Any]) -> dict[str, Any]:
        await self.collection.insert_one(item)
        return item

    async def update(self, item_id: str, data: dict[str, Any]) -> dict[str, Any] | None:
        if not data:
            return await self.get_by_id(item_id)
        payload = {**data, "updated_at": datetime.now(timezone.utc)}
        await self.collection.update_one({"id": item_id}, {"$set": payload})
        return await self.get_by_id(item_id)

    async def delete(self, item_id: str) -> bool:
        response = await self.collection.delete_one({"id": item_id})
        return response.deleted_count > 0


@dataclass
class Database:
    users: Collection
    teams: Collection
    members: Collection
    achievements: Collection
    _client: AsyncIOMotorClient | None = None

    async def close(self) -> None:
        if self._client is not None:
            self._client.close()


async def build_database(settings: Settings) -> Database:
    if settings.database_mode == "mongo":
        if AsyncIOMotorClient is None:
            raise RuntimeError(
                "MongoDB mode requires 'motor'. Install dependencies or set DATABASE_MODE=memory"
            )
        client = AsyncIOMotorClient(settings.mongo_uri)
        db = client[settings.mongo_db_name]
        users = MongoCollection(db["users"])
        teams = MongoCollection(db["teams"])
        members = MongoCollection(db["members"])
        achievements = MongoCollection(db["achievements"])
        return Database(users=users, teams=teams, members=members, achievements=achievements, _client=client)

    return Database(
        users=InMemoryCollection(),
        teams=InMemoryCollection(),
        members=InMemoryCollection(),
        achievements=InMemoryCollection(),
    )
