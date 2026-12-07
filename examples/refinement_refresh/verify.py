#!/usr/bin/env python3
"""Reproduce the published aggregate and primary paired result."""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

from reva.analysis import summarize_paired_outcomes

HERE = Path(__file__).resolve().parent


def load_records(path: Path = HERE / "confirmation_outcomes.jsonl") -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def reproduce() -> dict[str, Any]:
    records = load_records()
    expected = json.loads((HERE / "expected_summary.json").read_text(encoding="utf-8"))
    by_condition: dict[tuple[int, int], list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        by_condition[(record["h"], record["d"])].append(record)

    conditions = []
    for h, d in sorted(by_condition):
        group = by_condition[(h, d)]
        conditions.append(
            {
                "h": h,
                "d": d,
                "attempts": len(group),
                "successes": sum(record["success"] for record in group),
                "actions": sum(record["actions"] for record in group),
            }
        )

    selected = {record["block_id"]: record for record in by_condition[(2, 2)]}
    comparator = {record["block_id"]: record for record in by_condition[(2, 5)]}
    if selected.keys() != comparator.keys():
        raise ValueError("primary conditions do not contain identical paired blocks")
    block_ids = sorted(selected)
    paired = summarize_paired_outcomes(
        [comparator[block_id]["success"] for block_id in block_ids],
        [selected[block_id]["success"] for block_id in block_ids],
    )
    longer_prefix = {record["block_id"]: record for record in by_condition[(5, 2)]}
    if longer_prefix.keys() != selected.keys():
        raise ValueError("prefix conditions do not contain identical paired blocks")
    prefix_comparison = summarize_paired_outcomes(
        [selected[block_id]["success"] for block_id in block_ids],
        [longer_prefix[block_id]["success"] for block_id in block_ids],
    )
    report = {
        "prefix_comparison": prefix_comparison.to_dict(),
        "canonical_attempts": len(records),
        "recorded_actions": sum(record["actions"] for record in records),
        "conditions": conditions,
        "primary": {
            "paired_blocks": paired.matched_pairs,
            "selected_wins": paired.wins_b,
            "comparator_wins": paired.wins_a,
            "ties": paired.ties,
            "success_difference": paired.success_gap_b_minus_a,
            "reva_exact_interval": list(paired.success_gap_confidence_interval or ()),
            "paper_descriptive_interval": expected["prespecified_primary_comparison"][
                "descriptive_interval"
            ],
        },
    }
    _check_expected(report, expected)
    return report


def _check_expected(report: dict[str, Any], expected: dict[str, Any]) -> None:
    study = expected["study"]
    if report["canonical_attempts"] != study["canonical_attempts"]:
        raise ValueError("canonical attempt count differs from the paper")
    if report["recorded_actions"] != study["recorded_actions"]:
        raise ValueError("recorded action count differs from the paper")
    if report["conditions"] != expected["conditions"]:
        raise ValueError("condition totals differ from the paper")
    primary = expected["prespecified_primary_comparison"]
    for field in (
        "paired_blocks",
        "selected_wins",
        "comparator_wins",
        "ties",
    ):
        if report["primary"][field] != primary[field]:
            raise ValueError(f"primary {field} differs from the paper")
    if not math.isclose(
        report["primary"]["success_difference"],
        primary["success_difference"],
        abs_tol=1e-12,
    ):
        raise ValueError("primary success_difference differs from the paper")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print the full machine-readable report.")
    args = parser.parse_args()
    report = reproduce()
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0

    print("SmolVLA: retained benchmark outcomes")
    print("Actions/call | Denoising steps | Successes")
    for row in report["conditions"]:
        print(f"{row['h']:12} | {row['d']:15} | {row['successes']}/{row['attempts']}")
    primary = report["primary"]
    print(f"Paired success change (d=5 to d=2 at h=2): {100 * primary['success_difference']:+.1f} pp")
    print(f"Paired wins: {primary['selected_wins']}, losses: {primary['comparator_wins']}, ties: {primary['ties']}")
    prefix = report["prefix_comparison"]
    print(f"Later prefix comparison (h=2 to h=5 at d=2): {100 * prefix['success_gap_b_minus_a']:+.1f} pp")
    print("The paper reports 60.7% lower arithmetic per attempt for h=5;")
    print("similar observed success does not establish equivalence.")
    print(f"Verified {report['canonical_attempts']:,} retained attempts.")
    print("This checks existing records; it does not run the model or simulator.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
