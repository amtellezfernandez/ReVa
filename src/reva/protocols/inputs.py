"""Portable artifact identities and local resolution for native evaluations."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..evidence import sha256_file


@dataclass(frozen=True)
class InputArtifact:
    artifact_id: str
    kind: str
    sha256: str
    producer_id: str | None = None
    dependencies: tuple[str, ...] = ()

    @classmethod
    def from_mapping(cls, value: Any) -> InputArtifact:
        fields = {"artifact_id", "kind", "sha256", "producer_id", "dependencies"}
        if not isinstance(value, dict) or set(value) - fields:
            raise ValueError("input artifact must be a mapping of known identity fields")
        artifact_id, kind, digest = (value.get(key) for key in ("artifact_id", "kind", "sha256"))
        for name, item in (("artifact_id", artifact_id), ("kind", kind)):
            if not isinstance(item, str) or not item:
                raise ValueError(f"input artifact {name} must be a non-empty string")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("input artifact sha256 must be a lowercase digest")
        producer_id = value.get("producer_id")
        if producer_id is not None and (not isinstance(producer_id, str) or not producer_id):
            raise ValueError("input artifact producer_id must be a non-empty string or null")
        deps = value.get("dependencies", [])
        if (
            not isinstance(deps, list)
            or any(not isinstance(item, str) or not item for item in deps)
            or len(set(deps)) != len(deps)
        ):
            raise ValueError("input artifact dependencies must be a list of unique IDs")
        return cls(artifact_id, kind, digest, producer_id, tuple(deps))

    def to_dict(self) -> dict[str, Any]:
        return {
            "artifact_id": self.artifact_id,
            "kind": self.kind,
            "sha256": self.sha256,
            "producer_id": self.producer_id,
            "dependencies": list(self.dependencies),
        }


def parse_input_artifacts(values: Any) -> tuple[InputArtifact, ...]:
    if not isinstance(values, list):
        raise ValueError("input_artifacts must be a list")
    artifacts = tuple(InputArtifact.from_mapping(row) for row in values)
    by_id = {artifact.artifact_id: artifact for artifact in artifacts}
    if len(artifacts) != len(by_id):
        raise ValueError("input artifact IDs must be unique")
    resolved: set[str] = set()

    def visit(artifact_id: str, trail: frozenset[str]) -> None:
        if artifact_id in resolved:
            return
        if artifact_id in trail:
            raise ValueError("input artifact dependencies contain a cycle")
        if artifact_id not in by_id:
            raise ValueError(f"unknown input artifact dependency {artifact_id!r}")
        for dependency in by_id[artifact_id].dependencies:
            visit(dependency, trail | {artifact_id})
        resolved.add(artifact_id)

    for artifact in artifacts:
        visit(artifact.artifact_id, frozenset())
    return artifacts


def verify_input_artifacts(artifacts: tuple[InputArtifact, ...], files: Mapping[str, Path]) -> None:
    if set(files) != {item.artifact_id for item in artifacts}:
        raise ValueError("resolved input IDs must match the frozen input artifacts")
    for item in artifacts:
        path = files[item.artifact_id]
        if not path.is_file() or sha256_file(path) != item.sha256:
            raise ValueError(f"input artifact {item.artifact_id!r} does not match frozen digest")
