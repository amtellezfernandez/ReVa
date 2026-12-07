"""Evidence for explicitly declared task-conditioning fields at the policy boundary."""
from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping


def _json_value(value):
    if value is None or isinstance(value, (str, bool, int)):
        return True
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, (list, tuple)):
        return all(_json_value(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _json_value(item) for key, item in value.items())
    return False


def conditioning_evidence(payload: Mapping, keys: tuple[str, ...]) -> dict[str, str]:
    """Hash exact JSON values or native buffer contents, without logging raw inputs.

    This verifies availability at the adapter boundary, not consumption by a model.
    Opaque native objects must be converted by the adapter/observation producer.
    """
    evidence = {}
    for key in keys:
        if key not in payload:
            raise ValueError(f"Missing task conditioning field: {key}")
        value = payload[key]
        if value is None or isinstance(value, str) and not value.strip():
            raise ValueError(f"Empty task conditioning field: {key}")
        if isinstance(value, (list, tuple, dict, bytes, bytearray)) and not value:
            raise ValueError(f"Empty task conditioning field: {key}")
        try:
            if not _json_value(value):
                raise ValueError("not a finite JSON value")
            encoded = json.dumps(value, sort_keys=True, separators=(",", ":"),
                                 ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (TypeError, ValueError):
            try:
                view = memoryview(value)
            except TypeError as exc:
                raise ValueError(f"Unsupported or nonfinite task conditioning field: {key}") from exc
            if "O" in view.format or "P" in view.format:
                raise ValueError(f"Opaque buffer task conditioning field: {key}")
            if not view.nbytes:
                raise ValueError(f"Empty task conditioning field: {key}")
            # Include dtype/shape so equal bytes with different tensor semantics differ.
            header = json.dumps({"format": view.format, "shape": view.shape},
                                sort_keys=True, separators=(",", ":")).encode()
            encoded = b"buffer:" + header + b"\0" + view.tobytes()
        else:
            encoded = b"json:" + encoded
        evidence[key] = hashlib.sha256(encoded).hexdigest()
    return evidence
