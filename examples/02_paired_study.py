"""Freeze, run and audit the same reaching experiment as 01_first_evaluation.py."""

import argparse
import json
from pathlib import Path

import reva as rv

from _shared.reaching import LineSimulator, predict


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("runs/paired-study"))
    args = parser.parse_args()

    study = rv.PairedStudy(
        name="reach-target",
        task_id="reach-target",
        conditions=rv.condition_grid(
            action_prefix=[1, 2],
            fixed={"denoising_steps": None, "max_episode_steps": 8},
        ),
        seeds=(42, 43, 44),
    )
    plan = study.freeze()
    executor = rv.CampaignExecutor(
        plan,
        args.output,
        policy_factory=lambda attempt: rv.CallablePolicyAdapter(predict, policy_id="line-policy"),
        simulator_factory=lambda attempt: LineSimulator(),
    )
    execution = executor.run()
    audit = executor.audit()
    print(f"Recorded {audit.recorded_attempts}/{audit.planned_attempts} planned attempts.")
    print(f"All attempts recorded: {audit.attempts_complete}")
    print(f"Saved files verified: {audit.evidence_verified}")
    if not audit.attempts_complete or not audit.evidence_verified or execution.failed_attempt_ids:
        print(f"Check failed attempts in {args.output}")
        return 1

    # Use the campaign's pair identity to compare matching seeds across settings.
    conditions = {
        attempt.key.attempt_id: attempt.metadata["condition"]["action_prefix"]
        for attempt in plan.attempts
    }
    groups = {1: {}, 2: {}}
    for record in executor.ledger.records:
        if record["status"] != "completed":
            print(f"Attempt did not complete: {record['attempt_id']}")
            return 1
        summary = json.loads(Path(record["attempt_summary_path"]).read_text())
        groups[conditions[record["attempt_id"]]][record["pair_id"]] = summary["episodes"][0]

    print("Actions/call | Successes | Total model calls")
    for h, episodes in groups.items():
        successes = sum(row["success"] for row in episodes.values())
        calls = sum(row["policy_calls"] for row in episodes.values())
        print(f"{h:12} | {successes:3}/{len(episodes):<5} | {calls:17}")
    print(f"Results: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
