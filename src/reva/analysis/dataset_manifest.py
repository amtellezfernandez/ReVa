"""Compatibility imports for the historical outcome-conditioning dataset.

For a new study, use explicit input artifacts and the grouped split audit
instead of assuming the historical action width or horizon.
"""

from ..research.outcome_conditioning.dataset_manifest import (
    OUTCOMES,
    WINDOW,
    DatasetResolution,
    resolve_manifest,
)

__all__ = ["OUTCOMES", "WINDOW", "DatasetResolution", "resolve_manifest"]
