"""Shared evidence boundary for native evaluators outside the episode runner."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, Protocol

from ..evidence import build_artifact_manifest, environment_fingerprint, write_manifest_trust_anchor
from ..runtime_receipts import build_runtime_receipt, write_runtime_receipt
from .inputs import parse_input_artifacts, verify_input_artifacts

if TYPE_CHECKING:
    from ..campaigns.frozen_plan import PlannedAttempt


@dataclass(frozen=True)
class AttemptContext:
    """Evidence directory and identity supplied by the campaign executor."""

    output: Path
    plan_digest_sha256: str
    worker_id: str | None
    inputs: Mapping[str, Path] = field(default_factory=lambda: MappingProxyType({}))


@dataclass(frozen=True)
class ProtocolResult:
    """Native output semantics and measurements; binary task outcome is optional."""

    output_kind: str
    metrics: dict[str, Any] = field(default_factory=dict)
    task_outcome: bool | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.output_kind, str) or not self.output_kind:
            raise ValueError("output_kind must name the native representation")
        if not isinstance(self.metrics, dict):
            raise ValueError("metrics must be a mapping")
        json.dumps(self.metrics, allow_nan=False)
        if self.task_outcome is not None and type(self.task_outcome) is not bool:
            raise ValueError("task_outcome must be boolean or null")


class EvaluationProtocol(Protocol):
    """Implement native execution; ReVa owns scheduling and evidence commits."""

    protocol_id: str

    def validate(self, attempt: PlannedAttempt) -> None: ...

    def execute(self, attempt: PlannedAttempt, context: AttemptContext) -> ProtocolResult: ...


def run_native_attempt(
    protocol: EvaluationProtocol,
    attempt: PlannedAttempt,
    context: AttemptContext,
) -> dict[str, Any]:
    """Record a non-episode attempt with the same receipt and artifact machinery."""
    context.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic_ns()
    condition = attempt.metadata.get("condition", {})
    artifacts = parse_input_artifacts(condition.get("input_artifacts", []))
    verify_input_artifacts(artifacts, context.inputs)
    protocol.validate(attempt)
    result = protocol.execute(attempt, context)
    verify_input_artifacts(artifacts, context.inputs)
    if not isinstance(result, ProtocolResult):
        raise TypeError("evaluation protocol must return ProtocolResult")
    reserved = {"manifest.json", "summary.json", "runtime-receipt.json", "artifact-manifest.json"}
    for path in context.output.iterdir():
        if path.name in reserved or not path.is_file() or path.is_symlink():
            raise ValueError(
                "protocol artifacts must be non-reserved regular files in the attempt root"
            )
    environment = environment_fingerprint(protocol.protocol_id)
    reference = condition.get("model_reference")
    manifest = {
        "schema": "reva_native_attempt_manifest_v1",
        "protocol_id": protocol.protocol_id,
        "attempt_id": attempt.key.attempt_id,
        "plan_digest_sha256": context.plan_digest_sha256,
        "environment": environment,
        "config": {
            "seed": attempt.task_seed,
            "policy_seed": attempt.policy_seed,
            "seed_semantics": "assigned_to_protocol",
            "model_reference": reference,
        },
        "model_reference": reference,
        "input_artifacts": [item.to_dict() for item in artifacts],
        "experimental_units": condition.get("experimental_units"),
    }
    summary = {
        "schema": "reva_native_attempt_summary_v1",
        "campaign_status": "completed",
        "protocol_id": protocol.protocol_id,
        "output_kind": result.output_kind,
        "metrics": result.metrics,
        "task_outcome": result.task_outcome,
        "scientific_validity": "unverified",
    }
    _write_json(context.output / "manifest.json", manifest)
    _write_json(context.output / "summary.json", summary)
    write_runtime_receipt(
        context.output / "runtime-receipt.json",
        build_runtime_receipt(
            run_id=attempt.key.run_id,
            attempt_id=attempt.key.attempt_id,
            plan_digest_sha256=context.plan_digest_sha256,
            worker_id=context.worker_id,
            status="completed",
            started_monotonic_ns=started,
            completed_monotonic_ns=time.monotonic_ns(),
            backend_id=protocol.protocol_id,
            environment=environment,
        ),
    )
    artifact_path = context.output / "artifact-manifest.json"
    _write_json(artifact_path, build_artifact_manifest(context.output, status="completed"))
    write_manifest_trust_anchor(
        artifact_path, context.output.parent / f"{context.output.name}.artifact-manifest.sha256"
    )
    return summary


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8"
    )
