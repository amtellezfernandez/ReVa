"""Validate split assignments at a study-declared experimental unit."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Any


def audit_grouped_split(
    rows: Sequence[Mapping[str, Any]], *, group_key: str, split_key: str = "split"
) -> dict[str, Any]:
    """Detect groups crossing partitions; this does not establish data independence."""
    if not rows or not group_key or not split_key or group_key == split_key:
        raise ValueError("split audit requires rows and distinct group and partition keys")
    partitions: dict[str, set[str]] = {}
    counts: Counter[str] = Counter()
    for row in rows:
        group, split = row.get(group_key), row.get(split_key)
        if not isinstance(group, str) or not group or not isinstance(split, str) or not split:
            raise ValueError("split rows require non-empty group and partition identities")
        partitions.setdefault(group, set()).add(split)
        counts[split] += 1
    overlaps = {
        group: sorted(splits) for group, splits in sorted(partitions.items()) if len(splits) > 1
    }
    return {
        "group_key": group_key,
        "split_key": split_key,
        "partition_rows": dict(sorted(counts.items())),
        "group_count": len(partitions),
        "cross_partition_groups": overlaps,
        "disjoint_by_group": not overlaps,
    }
