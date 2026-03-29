import re

from app.services.database import Collection


async def generate_prefixed_id(collection: Collection, prefix: str, width: int = 4) -> str:
    pattern = re.compile(rf"^{re.escape(prefix)}-(\d+)$")
    records = await collection.list({}, None, [], 0, 100000)

    max_sequence = 0
    for record in records:
        record_id = record.get("id")
        if not isinstance(record_id, str):
            continue
        matched = pattern.match(record_id)
        if not matched:
            continue
        sequence = int(matched.group(1))
        if sequence > max_sequence:
            max_sequence = sequence

    next_sequence = max_sequence + 1
    return f"{prefix}-{next_sequence:0{width}d}"

