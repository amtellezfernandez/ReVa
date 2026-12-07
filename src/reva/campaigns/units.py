"""Ordered experimental-unit identities that are distinct from episode seeds."""

from typing import Any


def validate_experimental_units(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise ValueError("experimental_units must be a list ordered from broad to narrow")
    levels = set()
    result = []
    for row in value:
        if not isinstance(row, dict) or set(row) != {"level", "id"}:
            raise ValueError("each experimental unit requires level and id")
        level, unit_id = row["level"], row["id"]
        if not isinstance(level, str) or not level or not isinstance(unit_id, str) or not unit_id:
            raise ValueError("experimental unit level and id must be non-empty strings")
        if level in levels:
            raise ValueError("experimental unit levels must be unique within an attempt")
        levels.add(level)
        result.append({"level": level, "id": unit_id})
    return result
