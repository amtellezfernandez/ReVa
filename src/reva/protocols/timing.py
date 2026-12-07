"""Measure explicit native inference boundaries without coupling to a model framework."""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any, Literal


def measure_native_latency(
    invoke: Callable[[], Any],
    *,
    boundary: Literal["load", "preprocess", "state_update", "forward", "postprocess", "end_to_end"],
    warmup_calls: int,
    measured_calls: int,
    synchronize: Callable[[], None] | None = None,
    clock_ns: Callable[[], int] = time.perf_counter_ns,
) -> dict[str, Any]:
    """Record per-invocation wall time with an explicit completion boundary.

    The caller owns model state, sample selection and device synchronization.
    Run profiled stages separately from a production end-to-end measurement:
    intermediate synchronizations can change the total.
    """
    if boundary not in {
        "load",
        "preprocess",
        "state_update",
        "forward",
        "postprocess",
        "end_to_end",
    }:
        raise ValueError("unknown latency boundary")
    if type(warmup_calls) is not int or warmup_calls < 0:
        raise ValueError("warmup_calls must be a non-negative integer")
    if type(measured_calls) is not int or measured_calls < 1:
        raise ValueError("measured_calls must be a positive integer")
    if boundary == "load" and (warmup_calls != 0 or measured_calls != 1):
        raise ValueError("measure a cold load once per independently initialized attempt")
    for _ in range(warmup_calls):
        invoke()
    samples = []
    for _ in range(measured_calls):
        if synchronize is not None:
            synchronize()
        started = clock_ns()
        invoke()
        if synchronize is not None:
            synchronize()
        elapsed = clock_ns() - started
        if elapsed < 0:
            raise ValueError("latency clock moved backwards")
        samples.append(elapsed)

    return {
        "boundary": boundary,
        "clock_domain": "host_monotonic",
        "completion": "adapter_synchronized" if synchronize is not None else "host_return",
        "denominator": "invocation",
        "warmup_calls": warmup_calls,
        "measured_calls": measured_calls,
        "samples_ns": samples,
    }
