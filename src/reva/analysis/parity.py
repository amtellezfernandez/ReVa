from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from ..contracts import ActionChunk, Observation, ObservationIngestingPolicy, Policy
from ..conformance.action_semantics import ActionSpec, compare_action_specs, validate_action_chunk
from ..integrations.policy_trace import TracePolicy


@dataclass(frozen=True)
class NumericParityReport:
    """Observed numeric agreement, separate from exact trace identity."""

    shape: tuple[int, ...]
    compared_components: int
    different_components: int
    outside_tolerance_components: int
    max_absolute_error: float
    atol: float
    rtol: float

    @property
    def exact_equal(self) -> bool:
        """Numeric equality, not byte or dtype identity."""
        return self.different_components == 0

    @property
    def within_tolerance(self) -> bool:
        return self.outside_tolerance_components == 0

    def to_dict(self) -> dict[str, object]:
        return {
            "schema": "reva_numeric_parity_report_v1",
            "shape": list(self.shape),
            "compared_components": self.compared_components,
            "different_components": self.different_components,
            "outside_tolerance_components": self.outside_tolerance_components,
            "max_absolute_error": self.max_absolute_error,
            "exact_equal": self.exact_equal,
            "within_tolerance": self.within_tolerance,
            "atol": self.atol,
            "rtol": self.rtol,
            "relative_to": "reference",
        }


def compare_numeric_arrays(
    reference: object, candidate: object, *, atol: float, rtol: float
) -> NumericParityReport:
    """Compare aligned finite numeric scalars or rectangular nested sequences.

    A component passes when ``abs(candidate - reference) <= atol +
    rtol * abs(reference)``. Tolerances are explicit, nonnegative and finite.
    Numeric values must be finite and representable without conversion loss
    in Python float precision. Empty and ragged arrays are rejected. Convert
    external arrays or tensors to host sequences before calling this helper.

    This comparison does not establish observation identity, dtype identity,
    action semantics, or task equivalence. Exact trace checks are unchanged.
    """
    absolute = _finite_float(atol, "atol")
    relative = _finite_float(rtol, "rtol")
    if absolute < 0 or relative < 0:
        raise ValueError("tolerances must be nonnegative")

    left: list[float] = []
    right: list[float] = []
    shape = _flatten_numeric(reference, left)
    if _flatten_numeric(candidate, right) != shape:
        raise ValueError("numeric arrays must have identical shapes")

    different = outside = 0
    maximum = 0.0
    for expected, observed in zip(left, right):
        error = abs(observed - expected)
        limit = absolute + relative * abs(expected)
        if not math.isfinite(error) or not math.isfinite(limit):
            raise ValueError("numeric comparison exceeds finite arithmetic range")
        different += expected != observed
        outside += error > limit
        maximum = max(maximum, error)
    return NumericParityReport(shape, len(left), different, outside, maximum, absolute, relative)



def compare_native_boundaries(
    reference_inputs: Mapping[str, object],
    candidate_inputs: Mapping[str, object],
    reference_actions: object,
    candidate_actions: object,
    *,
    reference_action_spec: ActionSpec,
    candidate_action_spec: ActionSpec,
    atol: float,
    rtol: float,
) -> dict[str, object]:
    """Compare captured numeric model inputs and postprocessed action chunks.

    Input names must refer to equivalent native tensor boundaries. The caller
    owns matched raw observations, dtype/layout and transform provenance.
    Declared semantic mismatch is rejected even if numeric values match.
    """
    if not reference_inputs or set(reference_inputs) != set(candidate_inputs):
        raise ValueError("Native input tensor names must match and be nonempty")
    if any(not isinstance(name, str) or not name for name in reference_inputs):
        raise ValueError("Native input names must be nonempty strings")
    semantic_errors = compare_action_specs(reference_action_spec, candidate_action_spec)
    if semantic_errors:
        raise ValueError("Action semantics mismatch: " + "; ".join(semantic_errors))
    for name, actions, spec in (
        ("reference", reference_actions, reference_action_spec),
        ("candidate", candidate_actions, candidate_action_spec),
    ):
        errors = validate_action_chunk(actions, spec)
        if errors:
            raise ValueError(f"Invalid {name} action chunk: " + "; ".join(errors))
    inputs = {
        name: compare_numeric_arrays(reference_inputs[name], candidate_inputs[name],
                                     atol=atol, rtol=rtol).to_dict()
        for name in sorted(reference_inputs)
    }
    actions = compare_numeric_arrays(reference_actions, candidate_actions, atol=atol, rtol=rtol)
    return {
        "schema": "reva_native_boundary_parity_v1",
        "scope": "captured_numeric_inputs_and_postprocessed_actions",
        "inputs": inputs,
        "actions": actions.to_dict(),
        "declared_action_spec_match": True,
        "within_tolerance": actions.within_tolerance and all(
            item["within_tolerance"] for item in inputs.values()),
    }

def _finite_float(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite real number")
    try:
        number = float(value)
    except OverflowError as exc:
        raise ValueError(f"{label} exceeds finite arithmetic range") from exc
    if not math.isfinite(number):
        raise ValueError(f"{label} must be a finite real number")
    if number != value:
        raise ValueError(f"{label} cannot be represented without conversion loss")
    return number


def _flatten_numeric(value: object, result: list[float]) -> tuple[int, ...]:
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        if not len(value):
            raise ValueError("numeric arrays must be nonempty")
        child_shape = _flatten_numeric(value[0], result)
        for child in value[1:]:
            if _flatten_numeric(child, result) != child_shape:
                raise ValueError("numeric arrays must be rectangular")
        return (len(value), *child_shape)
    result.append(_finite_float(value, "array component"))
    return ()


@dataclass(frozen=True)
class PolicyParityReport:
    checked_observations: int
    identical_actions: int
    mismatches: tuple[dict[str, object], ...]

    @property
    def equrevaent(self) -> bool:
        return not self.mismatches

    def to_dict(self) -> dict[str, object]:
        return {
            "schema": "reva_policy_parity_report_v1",
            "checked_observations": self.checked_observations,
            "identical_actions": self.identical_actions,
            "equrevaent": self.equrevaent,
            "mismatches": list(self.mismatches),
        }


@dataclass(frozen=True)
class ObservationParityReport:
    checked_observations: int
    identical_observations: int
    mismatches: tuple[dict[str, object], ...]
    duplicate_sequences: tuple[int, ...] = ()

    @property
    def equrevaent(self) -> bool:
        return not self.mismatches

    def to_dict(self) -> dict[str, object]:
        return {
            "schema": "reva_observation_parity_report_v1",
            "checked_observations": self.checked_observations,
            "identical_observations": self.identical_observations,
            "duplicate_sequences": list(self.duplicate_sequences),
            "equrevaent": self.equrevaent,
            "mismatches": list(self.mismatches),
        }


def write_parity_report(
    path: Path,
    *,
    policy: PolicyParityReport | None = None,
    observations: ObservationParityReport | None = None,
    metadata: dict[str, object] | None = None,
) -> None:
    """Write deterministic parity evidence without claiming model validity."""
    if policy is None and observations is None:
        raise ValueError("at least one parity report is required")
    payload: dict[str, object] = {
        "schema": "reva_parity_report_v1",
        "metadata": dict(metadata or {}),
    }
    if policy is not None:
        payload["policy"] = policy.to_dict()
    if observations is not None:
        payload["observations"] = observations.to_dict()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def compare_policy_outputs(
    reference: Policy,
    instrumented: Policy,
    observations: Iterable[Observation],
    *,
    seed: int,
    denoising_steps: int | None,
) -> PolicyParityReport:
    reference.reset(seed=seed)
    instrumented.reset(seed=seed)
    mismatches: list[dict[str, object]] = []
    checked = identical = 0
    for observation in observations:
        expected_error: Exception | None = None
        actual_error: Exception | None = None
        try:
            expected = reference.predict(observation, denoising_steps=denoising_steps)
        except Exception as exc:
            expected = None
            expected_error = exc
        try:
            actual = instrumented.predict(observation, denoising_steps=denoising_steps)
        except Exception as exc:
            actual = None
            actual_error = exc
        expected_digest = _digest(expected) if expected is not None else None
        actual_digest = _digest(actual) if actual is not None else None
        checked += 1
        if expected_digest == actual_digest and expected_error is None and actual_error is None:
            identical += 1
        else:
            mismatches.append(
                {
                    "sequence": observation.sequence,
                    "expected_sha256": expected_digest,
                    "actual_sha256": actual_digest,
                    "expected_error": _error(expected_error),
                    "actual_error": _error(actual_error),
                }
            )
    return PolicyParityReport(checked, identical, tuple(mismatches))


def compare_recurrent_policy_outputs(
    reference: ObservationIngestingPolicy,
    instrumented: ObservationIngestingPolicy,
    observations: Iterable[Observation],
    *,
    prediction_sequences: Iterable[int],
    seed: int,
    denoising_steps: int | None = None,
) -> PolicyParityReport:
    """Compare native action outputs after the same ordered observation ingests."""
    frames = tuple(observations)
    sequences = tuple(frame.sequence for frame in frames)
    schedule = tuple(prediction_sequences)
    if not schedule or schedule != tuple(sorted(set(schedule))):
        raise ValueError("prediction sequences must be nonempty and strictly increasing")
    if sequences != tuple(sorted(set(sequences))) or not set(schedule).issubset(sequences):
        raise ValueError("observations must be ordered, unique and cover every prediction")
    planned = set(schedule)
    reference.reset(seed=seed)
    instrumented.reset(seed=seed)
    mismatches: list[dict[str, object]] = []
    compared = 0
    for frame in frames:
        reference.ingest(frame)
        instrumented.ingest(frame)
        if frame.sequence not in planned:
            continue
        left = reference.predict(frame, denoising_steps=denoising_steps)
        right = instrumented.predict(frame, denoising_steps=denoising_steps)
        if not isinstance(left, ActionChunk) or not isinstance(right, ActionChunk):
            raise TypeError("recurrent policy predictions must be action chunks")
        if _digest(left) != _digest(right):
            mismatches.append({"sequence": frame.sequence, "kind": "action_chunk_mismatch"})
        else:
            compared += 1
    return PolicyParityReport(len(schedule), compared, tuple(mismatches))



def probe_recurrent_history(
    policy: Policy,
    reference_history: Iterable[Observation],
    alternate_history: Iterable[Observation],
    probe: Observation,
    *,
    seed: int,
    atol: float,
    rtol: float,
    denoising_steps: int | None = None,
    state_update_mode: str = "observation",
) -> dict[str, object]:
    """Probe history-sensitive output with fixed final observation and reset seed.

    The two histories must have identical sequence schedules strictly before
    the shared probe. Replay each history twice, interleaved, to check reset
    reproducibility. This measures behavior for the supplied intervention,
    not model internals or a universal claim of recurrence.
    """
    if state_update_mode not in ("observation", "prediction"):
        raise ValueError("Probe requires observation or prediction state_update_mode")
    left, right = tuple(reference_history), tuple(alternate_history)
    sequences = tuple(frame.sequence for frame in left)
    if (not sequences or sequences != tuple(frame.sequence for frame in right)
            or sequences != tuple(sorted(set(sequences))) or sequences[-1] >= probe.sequence):
        raise ValueError("Histories must share a strictly increasing pre-probe sequence schedule")
    if not compare_observation_streams(left, right).mismatches:
        raise ValueError("Histories must differ")

    def run(history):
        import copy
        history, final_frame = copy.deepcopy((history, probe))
        policy.reset(seed=seed)
        if state_update_mode == "observation":
            for frame in (*history, final_frame):
                policy.ingest(frame)
        else:
            for frame in history:
                policy.predict(frame, denoising_steps=denoising_steps)
        result = policy.predict(final_frame, denoising_steps=denoising_steps)
        if not isinstance(result, ActionChunk):
            raise TypeError("Recurrent prediction must be an action chunk")
        # Snapshot now: native output buffers can be reused by later predictions.
        return copy.deepcopy(result.actions)

    try:
        a, b, a_repeat, b_repeat = run(left), run(right), run(left), run(right)
        repeat_a = compare_numeric_arrays(a, a_repeat, atol=atol, rtol=rtol)
        repeat_b = compare_numeric_arrays(b, b_repeat, atol=atol, rtol=rtol)
        effect = compare_numeric_arrays(a, b, atol=atol, rtol=rtol)
        reproducible = repeat_a.within_tolerance and repeat_b.within_tolerance
        return {
            "schema": "reva_recurrent_history_probe_v1",
            "seed": seed, "history_sequences": list(sequences), "probe_sequence": probe.sequence,
            "state_update_mode": state_update_mode,
            "reset_reproducible": reproducible,
            "history_effect_observed": not effect.within_tolerance if reproducible else None,
            "reference_replay": repeat_a.to_dict(), "alternate_replay": repeat_b.to_dict(),
            "history_comparison": effect.to_dict(),
        }
    finally:
        policy.reset(seed=seed)

def compare_policy_trace_files(reference_path: Path, instrumented_path: Path) -> PolicyParityReport:
    """Compare two frozen policy traces without importing either policy runtime.

    The comparison includes action payloads, action metadata, sequence coverage,
    and the observation digest binding carried by each trace row. It is evidence
    of trace equrevaence only; it does not establish model quality or task
    correctness.
    """
    reference = TracePolicy.from_jsonl(reference_path, policy_id="reference")
    instrumented = TracePolicy.from_jsonl(instrumented_path, policy_id="instrumented")
    expected = {row.sequence: row for row in reference.rows}
    actual = {row.sequence: row for row in instrumented.rows}
    mismatches: list[dict[str, object]] = []
    identical = 0
    for sequence in sorted(set(expected) | set(actual)):
        left = expected.get(sequence)
        right = actual.get(sequence)
        if left is None or right is None:
            mismatches.append(
                {
                    "sequence": sequence,
                    "kind": "missing_trace_row",
                    "reference_present": left is not None,
                    "instrumented_present": right is not None,
                }
            )
            continue
        left_action = _trace_action_digest(left.actions, left.metadata)
        right_action = _trace_action_digest(right.actions, right.metadata)
        if left_action == right_action and left.observation_sha256 == right.observation_sha256:
            identical += 1
            continue
        mismatches.append(
            {
                "sequence": sequence,
                "kind": "trace_row_mismatch",
                "reference_action_sha256": left_action,
                "instrumented_action_sha256": right_action,
                "reference_observation_sha256": left.observation_sha256,
                "instrumented_observation_sha256": right.observation_sha256,
            }
        )
    return PolicyParityReport(len(set(expected) | set(actual)), identical, tuple(mismatches))


def compare_observation_streams(
    reference: Iterable[Observation], instrumented: Iterable[Observation]
) -> ObservationParityReport:
    """Compare observation identity and payloads before output parity."""
    expected: dict[int, list[Observation]] = {}
    actual: dict[int, list[Observation]] = {}
    for observation in reference:
        expected.setdefault(observation.sequence, []).append(observation)
    for observation in instrumented:
        actual.setdefault(observation.sequence, []).append(observation)
    mismatches: list[dict[str, object]] = []
    identical = 0
    duplicates = tuple(
        sorted(
            sequence
            for sequence in set(expected) | set(actual)
            if len(expected.get(sequence, ())) > 1 or len(actual.get(sequence, ())) > 1
        )
    )
    checked = 0
    for sequence in sorted(set(expected) | set(actual)):
        left = expected.get(sequence, [])
        right = actual.get(sequence, [])
        checked += max(len(left), len(right))
        if sequence in duplicates:
            mismatches.append(
                {
                    "sequence": sequence,
                    "kind": "duplicate_sequence",
                    "expected_count": len(left),
                    "actual_count": len(right),
                }
            )
            continue
        left_digest = _observation_digest(left[0]) if left else None
        right_digest = _observation_digest(right[0]) if right else None
        if left_digest == right_digest:
            identical += 1
        else:
            mismatches.append(
                {
                    "sequence": sequence,
                    "expected_sha256": left_digest,
                    "actual_sha256": right_digest,
                }
            )
    return ObservationParityReport(checked, identical, tuple(mismatches), duplicates)


def _digest(action: ActionChunk) -> str:
    payload = {"actions": action.actions, "metadata": action.metadata}
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, default=str, separators=(",", ":")).encode()
    ).hexdigest()


def _trace_action_digest(actions: tuple[object, ...], metadata: dict[str, object]) -> str:
    return hashlib.sha256(
        json.dumps(
            {"actions": actions, "metadata": metadata},
            sort_keys=True,
            default=str,
            separators=(",", ":"),
        ).encode()
    ).hexdigest()


def _observation_digest(observation: Observation) -> str:
    payload = {
        "sequence": observation.sequence,
        "sim_time_s": observation.sim_time_s,
        "payload": observation.payload,
        "source_timestamp": observation.source_timestamp,
    }
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, default=str, separators=(",", ":")).encode()
    ).hexdigest()


def _error(error: Exception | None) -> str | None:
    return f"{type(error).__name__}: {error}" if error is not None else None
